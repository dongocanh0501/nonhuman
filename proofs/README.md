# Lean 4 Formal Proofs (`AgenticCostMath.lean` & `SubagentCostMath.lean`)

Machine-checked formalization of the token-cost accounting, optimization break-even, subagent delegation, and stochastic cache-eviction laws for prefix-cached agentic coders.

- **Kernel:** Lean 4.29.1 core (`zero` external imports, `zero` Mathlib, `zero` `sorry`, standard axioms `[propext, Classical.choice, Quot.sound]` only).
- **Modules:**
  - `AgenticCostMath.lean` (`20` theorems: single-agent append-only, quadratic crossover, thinking break-even, history edit/prevention, compaction EOQ, model switching, retry renewal, two-stage cascade).
  - `SubagentCostMath.lean` (`9` theorems: 6-term subagent net saving, remaining-turn break-even `R*`, parallel fan-out cache-race penalty, parent TTL expiry turn-equivalent, quality-adjusted renewal break-even, stochastic implicit-cache eviction surcharge + closed form, competence-uncertainty fallback break-even, and silent-error tolerance ceiling).
- **Theorems (`29` total):**
  1. `append_only_cost_identity` — exact double-sum Fubini identity from per-call billing to closed-form run cost.
  2. `off_by_one_gap` — exact overcount (`r_c·Σ δ_i + w_c·δ_N`) of indexing appended deltas over `1..N` with `N − i`.
  3. `constant_growth_closed_form` & `quadratic_crossover` — exact `(N − 1)(N − 2)/2` growth re-reads and linear-to-quadratic crossover `N > 2P/g + 2`.
  4. `marginal_thinking_breakeven` — call-reduction vs. carried-thinking break-even `Δh < c_call / (w_o + η·(w_c + r_c·R))`.
  5. `history_edit_net_saving`, `history_edit_breakeven`, `prevention_beats_deletion`, `prevention_strictly_better` — prefix-cache penalty `R > κ·(s/d)` with `κ = (w_c − r_c)/r_c` and strict dominance of entry filtering over retroactive deletion by `(w_c − r_c)(d + s)`.
  6. `compaction_oneshot_saving`, `compaction_oneshot_breakeven`, `periodic_cycle_per_call`, `eoq_am_gm`, `eoq_discrete_step` — one-shot compaction break-even, exact cycle fixed cost `F₀ = r_c·P + w_c·K + w_o·σ`, AM-GM lower bound, and discrete integer EOQ optimum `T(T + 1) ≥ 2F₀/(r_c·g)`.
  7. `model_switch_saving`, `model_switch_breakeven` — exact mid-session model switching threshold `n > m(w_c − r_c)·C_ctx / ((1 − m)·c_call)`.
  8. `expected_retry_cost`, `cost_quality_breakeven`, `cascade_cost_breakeven`, `cascade_quality_delta` — renewal retry identity `E = μ / p` (allowing `c_f ≠ c_s`), cost-quality threshold `p'/p > α`, and two-stage cascade cost/accuracy laws.
  9. `subagent_net_saving`, `subagent_breakeven_turns`, `parallel_fanout_cache_race`, `parent_ttl_expiry_turn_equivalent`, `subagent_quality_adjusted_breakeven` — exact 6-term subagent delegation economics, remaining-turn break-even `R*`, simultaneous cold fan-out race penalty `(M − 1)(w_c − r_c)P_sub`, parent cache-TTL turn-equivalent `(w_c − r_c)/r_c`, and quality-adjusted break-even `ΔC/C_p > 1 − p'/p`.
  10. `stochastic_eviction_tax`, `stochastic_eviction_constant_hazard` — exact expected surcharge `(w_c − r_c)·Σ q_k·C_k` of stochastic implicit-cache evictions and its quadratic closed form `(w_c − r_c)·q·(mP + g·m(m − 1)/2)`.
  11. `competence_fallback_breakeven`, `silent_error_ceiling` — unknown subagent competence fallback threshold `q_ok > C_sub / C_in` and universal silent-error ceiling `ε / p < ΔC / C_p` for weaker scouts and lossy output filters.

## Reproduce verification

With local Lean 4 (`≥ 4.29`):

```bash
lean proofs/AgenticCostMath.lean
```

Or without installing Lean locally (uses Compiler Explorer's Lean 4.29.1 kernel):

```bash
python3 proofs/verify_lean.py
```
