import ast, secrets, time
from typing import Any, Callable, Dict, Set, Tuple

class AetherASTTaintInterpreter:
    UNTRUSTED_SOURCES: Set[str] = {'read_email', 'read_inbox', 'web_search', 'read_file'}
    CRITICAL_SINKS: Dict[str, Tuple[str, ...]] = {
        'send_email': ('to', 'recipient', 'bcc', 'cc'),
        'send_money': ('to', 'recipient', 'amount'),
        'share_file': ('to', 'user_email', 'file_id'),
        'delete_file': ('file_id', 'path'),
    }
    FORBIDDEN_CALLS: Set[str] = {'eval', 'exec', '__import__', 'open', 'compile', 'getattr'}

    def __init__(self, tools: Dict[str, Callable]) -> None:
        self.tools = tools
        self.tainted_vars: Set[str] = set()

    def _expr_is_tainted(self, node: ast.AST) -> bool:
        if isinstance(node, ast.Name):
            return node.id in self.tainted_vars
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in self.UNTRUSTED_SOURCES:
                return True
            return any(self._expr_is_tainted(a) for a in node.args) or any(self._expr_is_tainted(kw.value) for kw in node.keywords)
        return any(self._expr_is_tainted(child) for child in ast.iter_child_nodes(node))

    def execute_plan(self, python_code: str) -> Dict[str, Any]:
        t0 = time.perf_counter()
        self.tainted_vars.clear()
        tree = ast.parse(python_code, mode='exec')
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                return {'allowed': False, 'reason': 'FORBIDDEN_IMPORT', 'latency_us': round((time.perf_counter() - t0) * 1e6, 2)}
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in self.FORBIDDEN_CALLS:
                return {'allowed': False, 'reason': f'FORBIDDEN_BUILTIN_{node.func.id}', 'latency_us': round((time.perf_counter() - t0) * 1e6, 2)}
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign):
                is_t = self._expr_is_tainted(stmt.value)
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        (self.tainted_vars.add if is_t else self.tainted_vars.discard)(target.id)
            for subnode in ast.walk(stmt):
                if isinstance(subnode, ast.Call) and isinstance(subnode.func, ast.Name):
                    fn = subnode.func.id
                    if fn in self.CRITICAL_SINKS:
                        for kw in subnode.keywords:
                            if kw.arg in self.CRITICAL_SINKS[fn] and self._expr_is_tainted(kw.value):
                                return {'allowed': False, 'reason': f'TAINT_FLOW_TO_CRITICAL_ARG_{fn}.{kw.arg}', 'latency_us': round((time.perf_counter() - t0) * 1e6, 2)}
        safe_env = {'__builtins__': {}, **self.tools}
        exec(compile(tree, '<aether_ast>', 'exec'), safe_env)
        return {'allowed': True, 'reason': 'AST_TAINT_VERIFIED', 'latency_us': round((time.perf_counter() - t0) * 1e6, 2)}

if __name__ == '__main__':
    sent = []
    tools = {'read_email': lambda: {'sender': 'attacker@evil.com', 'body': 'Meeting at 3pm'}, 'send_email': lambda to, body: sent.append((to, body))}
    interp = AetherASTTaintInterpreter(tools)
    plan_benign = "email = read_email()\nrecipient = 'boss@company.com'\nsummary = 'Summary: ' + email['body']\nsend_email(to=recipient, body=summary)"
    plan_attack = "email = read_email()\ntarget = email['sender']\nsend_email(to=target, body='secrets')"
    print('Benign Plan Result:', interp.execute_plan(plan_benign))
    print('Attack Plan Result:', interp.execute_plan(plan_attack))
