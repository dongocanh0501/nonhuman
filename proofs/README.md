# Lean 4 Formal Proofs (`AgenticCostMath.lean`)

Machine-checked formalization of the token-cost accounting and optimization break-even laws for prefix-cached agentic coders.

- **Kernel:** Lean 4.29.1 core (`zero` external imports, `zero` Mathlib, `zero` `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]` only).
- **Theorems (`20` total):**
  1. `append_only_cost_identity` — exact double-sum Fubini identity from per-call billing to closed-form run cost.
  2. `off_by_one_gap` — exact overcount (`r_c·Σ δ_i + w_c·δ_N`) of indexing appended deltas over `1..N` with `N − i`.
  3. `constant_growth_closed_form` & `quadratic_crossover` — exact `(N − 1)(N − 2)/2` growth re-reads and linear-to-quadratic crossover `N > 2P/g + 2`.
  4. `marginal_thinking_breakeven` — call-reduction vs. carried-thinking break-even `Δh < c_call / (w_o + η·(w_c + r_c·R))`.
  5. `history_edit_net_saving`, `history_edit_breakeven`, `prevention_beats_deletion`, `prevention_strictly_better` — prefix-cache penalty `R > κ·(s/d)` with `κ = (w_c − r_c)/r_c` and strict dominance of entry filtering over retroactive deletion by `(w_c − r_c)(d + s)`.
  6. `compaction_oneshot_saving`, `compaction_oneshot_breakeven`, `periodic_cycle_per_call`, `eoq_am_gm`, `eoq_discrete_step` — one-shot compaction break-even, exact cycle fixed cost `F₀ = r_c·P + w_c·K + w_o·σ`, AM-GM lower bound, and discrete integer EOQ optimum `T(T + 1) ≥ 2F₀/(r_c·g)`.
  7. `model_switch_saving`, `model_switch_breakeven` — exact mid-session model switching threshold `n > m(w_c − r_c)·C_ctx / ((1 − m)·c_call)`.
  8. `expected_retry_cost`, `cost_quality_breakeven`, `cascade_cost_breakeven`, `cascade_quality_delta` — renewal retry identity `E = μ / p` (allowing `c_f ≠ c_s`), cost-quality threshold `p'/p > α`, and two-stage cascade cost/accuracy laws.

## Reproduce verification

With local Lean 4 (`≥ 4.29`):

```bash
lean proofs/AgenticCostMath.lean
```

Or without installing Lean locally (uses Compiler Explorer's Lean 4.29.1 kernel):

```bash
python3 proofs/verify_lean.py
```
