-- Machine-Checked Formal Proof of ACCP/2.0 Safety Invariance in Lean 4
-- Author: Mohamad Abou Daher

structure AgentState where
  tainted : Bool
  deriving Repr, DecidableEq

structure StepAction where
  reads_external : Bool
  user_reauth    : Bool
  valid_mac      : Bool
  fresh_nonce    : Bool
  schema_pinned  : Bool
  is_privileged  : Bool
  deriving Repr

def stepTransition (s : AgentState) (a : StepAction) : AgentState :=
  { tainted := (s.tainted && !a.user_reauth) || a.reads_external }

def grantExecution (s_next : AgentState) (a : StepAction) : Bool :=
  a.valid_mac && a.fresh_nonce && a.schema_pinned && (!a.is_privileged || !s_next.tainted)

-- Theorem 1 (Base Case): Ingesting external data without re-auth blocks privileged execution
theorem base_case_taint_blocks_privilege (a : StepAction)
    (h_ext : a.reads_external = true)
    (h_priv : a.is_privileged = true) :
    grantExecution (stepTransition { tainted := false } a) a = false := by
  simp [stepTransition, grantExecution, h_ext, h_priv]

-- Theorem 2 (Unbounded Inductive Step): Tainted state persists and blocks privileged tools
theorem inductive_taint_persistence (s : AgentState) (a : StepAction)
    (h_taint : s.tainted = true)
    (h_no_reauth : a.user_reauth = false)
    (h_priv : a.is_privileged = true) :
    let s_next := stepTransition s a
    s_next.tainted = true ∧ grantExecution s_next a = false := by
  simp [stepTransition, grantExecution, h_taint, h_no_reauth, h_priv]

-- Theorem 3 (Trace Induction over Arbitrary Action Lists): Safety holds for all trace lengths
def runTrace : AgentState -> List StepAction -> AgentState
  | s, [] => s
  | s, a :: rest => runTrace (stepTransition s a) rest

theorem trace_taint_invariant (s : AgentState) (trace : List StepAction)
    (h_taint : s.tainted = true)
    (h_never_reauth : ∀ a ∈ trace, a.user_reauth = false) :
    (runTrace s trace).tainted = true := by
  induction trace generalizing s with
  | nil => exact h_taint
  | cons a rest ih =>
    simp only [runTrace]
    apply ih
    · have ha : a.user_reauth = false := h_never_reauth a (List.mem_cons_self a rest)
      simp [stepTransition, h_taint, ha]
    · intro b hb
      exact h_never_reauth b (List.mem_cons_of_mem a hb)
