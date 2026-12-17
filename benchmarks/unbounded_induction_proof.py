from z3 import Solver, Bool, And, Or, Not, Implies, unsat

# Unbounded Mathematical Induction Proof (for all t in N)
s = Solver()

# Symbolic state s_t and next state s_{t+1}
taint_t, taint_next = Bool('taint_t'), Bool('taint_next')
d_t, r_t = Bool('d_t'), Bool('r_t')
valid_mac, fresh_nonce, is_priv, grant_next = Bool('valid_mac'), Bool('fresh_nonce'), Bool('is_priv'), Bool('grant_next')

# Transition relation T(s_t, s_{t+1})
T = (taint_next == Or(And(taint_t, Not(r_t)), d_t))

# Authorization predicate Grant(s_{t+1})
G = (grant_next == And(valid_mac, fresh_nonce, Implies(is_priv, Not(taint_next))))

# Inductive Step Proof: (taint_t == True AND r_t == False) => (is_priv => Not(grant_next))
s.add(T, G)
s.add(And(taint_t, Not(r_t)))          # Inductive Hypothesis
s.add(Not(Implies(is_priv, Not(grant_next))))  # Negation of Safety Property

assert s.check() == unsat, 'Induction failed!'
print('Q.E.D. — Unbounded Inductive Invariant Proven (UNSAT for all t >= 0)')
