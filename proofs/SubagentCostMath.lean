/-
  SubagentCostMath.lean
  Machine-checked formalization of subagent delegation economics and stochastic
  implicit-cache eviction hazard (Theorems 9-14 extending AgenticCostMath.lean).
  Verified with Lean 4.29.1 core (zero external imports, zero sorry, standard axioms only).
-/

namespace SubagentCostMath

/-! ### Exact rational helpers -/

private theorem rat_nat_add (a b : Nat) : (((a + b : Nat) : Rat)) = (a : Rat) + (b : Rat) :=
  Rat.natCast_add a b

private theorem rat_nat_one : (((1 : Nat) : Rat)) = 1 := rfl

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]
  exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

private theorem rat_div_lt_iff {a b c : Rat} (hc : 0 < c) :
    a / c < b ↔ a < b * c := by
  constructor
  · intro h
    have h1 : 0 < (b - a / c) * c := Rat.mul_pos (by grind) hc
    have h2 : (b - a / c) * c = b * c - a := by grind
    grind
  · intro h
    have h1 : 0 < (b * c - a) / c := rat_div_pos (by grind) hc
    have h2 : (b * c - a) / c = b - a / c := by grind
    grind

/-! ### Finite sums over `0 .. n-1` -/

def finSum (n : Nat) (f : Nat → Rat) : Rat :=
  match n with
  | 0 => 0
  | k + 1 => finSum k f + f k

theorem finSum_succ (n : Nat) (f : Nat → Rat) :
    finSum (n + 1) f = finSum n f + f n := rfl

theorem finSum_succ_shift (n : Nat) (f : Nat → Rat) :
    finSum (n + 1) f = f 0 + finSum n (fun k => f (k + 1)) := by
  induction n with
  | zero => simp [finSum]; grind
  | succ k ih =>
    rw [finSum_succ (k + 1) f, ih, finSum_succ k (fun j => f (j + 1))]
    grind

theorem finSum_add (n : Nat) (f g : Nat → Rat) :
    finSum n (fun i => f i + g i) = finSum n f + finSum n g := by
  induction n with
  | zero => simp [finSum]; grind
  | succ k ih => simp only [finSum_succ, ih]; grind

theorem finSum_mul_left (n : Nat) (c : Rat) (f : Nat → Rat) :
    finSum n (fun i => c * f i) = c * finSum n f := by
  induction n with
  | zero => simp [finSum]
  | succ k ih => simp only [finSum_succ, ih]; grind

theorem finSum_const (n : Nat) (c : Rat) :
    finSum n (fun _ => c) = (n : Rat) * c := by
  induction n with
  | zero => simp [finSum]
  | succ k ih =>
    rw [finSum_succ, ih, rat_nat_add, rat_nat_one]
    grind

theorem finSum_congr (n : Nat) (f g : Nat → Rat) (h : ∀ i, i < n → f i = g i) :
    finSum n f = finSum n g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    rw [finSum_succ, finSum_succ, ih (fun i hi => h i (by omega)), h k (by omega)]

/-! ### Theorems 9–13: Subagent Delegation & Multi-Agent Prefix Economics -/

/--
**Theorem 9 (Exact 6-Term Subagent Net Saving Identity).**
Compares inline execution (`k` parent turns reading `C_p`, internal work `C_work`,
appending `Δ_raw` re-read across `R` remaining turns) against subagent delegation
(`1` parent orchestration turn, brief `b` + compressed summary `ρ·Δ_raw`, subagent
prefix tax `P_tax = μ·P_sub·(wc·u_s + rc·(m - u_s))`, subagent work `μ·C_work_sub`,
handoff output `wo·y_orch`, and parent cache-TTL expiry indicator `ttl ∈ {0, 1}`).
-/
theorem subagent_net_saving
    (C_p Δ_raw ρ b k R wc rc wo μ P_tax C_work C_work_sub y_orch ttl : Rat) :
    (k * rc * C_p + C_work + R * rc * Δ_raw)
      - (rc * C_p + wc * (b + ρ * Δ_raw) + wo * y_orch + R * rc * (b + ρ * Δ_raw)
          + P_tax + μ * C_work_sub + ttl * (wc - rc) * C_p)
    = R * rc * ((1 - ρ) * Δ_raw - b)
      + (k - 1) * rc * C_p
      + (C_work - μ * C_work_sub)
      - P_tax
      - (wc * (b + ρ * Δ_raw) + wo * y_orch)
      - ttl * (wc - rc) * C_p := by
  grind

/--
**Theorem 10 (Subagent Remaining-Turn Break-Even).**
Whenever net parent compression `(1 - ρ)·Δ_raw - b > 0`, delegating saves billed tokens
iff remaining parent turns `R` exceed `F_gap / (rc · ((1 - ρ)·Δ_raw - b))`.
-/
theorem subagent_breakeven_turns
    (R rc ρ Δ_raw b F_gap : Rat) (hrc : 0 < rc) (hcomp : b < (1 - ρ) * Δ_raw) :
    R * rc * ((1 - ρ) * Δ_raw - b) - F_gap > 0
      ↔ R > F_gap / (rc * ((1 - ρ) * Δ_raw - b)) := by
  have hden : 0 < rc * ((1 - ρ) * Δ_raw - b) := Rat.mul_pos hrc (by grind)
  have h := rat_div_lt_iff (a := F_gap) (b := R) hden
  constructor
  · intro hyp; exact h.mpr (by grind)
  · intro hyp; have := h.mp hyp; grind

/--
**Theorem 11 (Parallel Fan-Out Cache-Race Penalty).**
Launching `M` parallel subagents sharing prefix `P_sub` simultaneously (all cold-writing
before chunk 1 streams) wastes exactly `(M - 1)·(wc - rc)·P_sub` vs. 1-TTFT staggering.
-/
theorem parallel_fanout_cache_race (M wc rc P_sub : Rat) :
    M * (wc * P_sub) - (wc * P_sub + (M - 1) * (rc * P_sub))
      = (M - 1) * (wc - rc) * P_sub := by
  grind

/--
**Theorem 12 (Parent Cache-TTL Expiry Turn-Equivalent).**
A single parent cache expiration during a slow subagent wait costs `(wc - rc)·C_p`,
equivalent to `(wc - rc) / rc` full parent context reads (`24` turns at `1.25 / 0.05`).
-/
theorem parent_ttl_expiry_turn_equivalent (wc rc C_p : Rat) (hrc : 0 < rc) (hC : 0 < C_p) :
    ((wc - rc) * C_p) / (rc * C_p) = (wc - rc) / rc := by
  have hpos : 0 < rc * C_p := Rat.mul_pos hrc hC
  grind

/--
**Theorem 13 (Quality-Adjusted Subagent Break-Even under Renewal `E[C]/p`).**
If delegating saves `ΔC` relative to inline cost `C_p` while shifting task resolve rate
from `p` to `p'`, expected cost per resolved task improves iff `ΔC / C_p > 1 - p' / p`.
-/
theorem subagent_quality_adjusted_breakeven (C_p ΔC p p' : Rat)
    (hC : 0 < C_p) (hp : 0 < p) (hp' : 0 < p') :
    (C_p - ΔC) / p' < C_p / p ↔ ΔC / C_p > 1 - p' / p := by
  have hpp' : 0 < p * p' := Rat.mul_pos hp hp'
  have h1 : (C_p - ΔC) / p' < C_p / p ↔ (C_p - ΔC) * p < C_p * p' := by
    constructor
    · intro h
      have hpos : 0 < (C_p / p - (C_p - ΔC) / p') * (p * p') := Rat.mul_pos (by grind) hpp'
      have hsimp : (C_p / p - (C_p - ΔC) / p') * (p * p') = C_p * p' - (C_p - ΔC) * p := by grind
      grind
    · intro h
      have hpos : 0 < (C_p * p' - (C_p - ΔC) * p) / (p * p') := rat_div_pos (by grind) hpp'
      have hsimp : (C_p * p' - (C_p - ΔC) * p) / (p * p') = C_p / p - (C_p - ΔC) / p' := by grind
      grind
  have h2 : (C_p - ΔC) * p < C_p * p' ↔ C_p * (p - p') < ΔC * p := by
    constructor <;> intro h <;> grind
  have h3 : C_p * (p - p') < ΔC * p ↔ (p - p') / p < ΔC / C_p := by
    have hCp : 0 < C_p * p := Rat.mul_pos hC hp
    constructor
    · intro h
      have hpos : 0 < (ΔC * p - C_p * (p - p')) / (C_p * p) := rat_div_pos (by grind) hCp
      have hsimp : (ΔC * p - C_p * (p - p')) / (C_p * p) = ΔC / C_p - (p - p') / p := by grind
      grind
    · intro h
      have hpos : 0 < (ΔC / C_p - (p - p') / p) * (C_p * p) := Rat.mul_pos (by grind) hCp
      have hsimp : (ΔC / C_p - (p - p') / p) * (C_p * p) = ΔC * p - C_p * (p - p') := by grind
      grind
  have h4 : (p - p') / p = 1 - p' / p := by grind
  rw [h1, h2, h3, h4]

/-! ### Theorem 14: Stochastic Implicit-Cache Eviction Hazard -/

def callCost (P u wc rc wo : Rat) (δ y : Nat → Rat) : Nat → Rat
  | 0 => wc * (u * P) + rc * ((1 - u) * P) + wo * y 0
  | k + 1 => rc * (P + finSum k δ) + wc * δ k + wo * y (k + 1)

def stochasticCallCost (P u wc rc wo : Rat) (δ y q : Nat → Rat) : Nat → Rat
  | 0 => wc * (u * P) + rc * ((1 - u) * P) + wo * y 0
  | k + 1 =>
      (1 - q k) * (rc * (P + finSum k δ))
        + q k * (wc * (P + finSum k δ))
        + wc * δ k + wo * y (k + 1)

/--
**Theorem 14a (Exact Stochastic Eviction Surcharge).**
Per-step eviction probabilities `q k` add exact expected surcharge
`(wc - rc) · Σ_{k=0}^{N-2} q_k · (P + Σ_{i<k} δ_i)` above the zero-break identity.
-/
theorem stochastic_eviction_tax (m : Nat) (P u wc rc wo : Rat) (δ y q : Nat → Rat) :
    finSum (m + 1) (stochasticCallCost P u wc rc wo δ y q)
      - finSum (m + 1) (callCost P u wc rc wo δ y)
    = (wc - rc) * finSum m (fun k => q k * (P + finSum k δ)) := by
  rw [finSum_succ_shift m (stochasticCallCost P u wc rc wo δ y q),
      finSum_succ_shift m (callCost P u wc rc wo δ y)]
  simp only [stochasticCallCost, callCost]
  have hsub :
      finSum m (fun k => (1 - q k) * (rc * (P + finSum k δ))
                  + q k * (wc * (P + finSum k δ))
                  + wc * δ k + wo * y (k + 1))
        = finSum m (fun k => rc * (P + finSum k δ) + wc * δ k + wo * y (k + 1))
          + finSum m (fun k => (wc - rc) * (q k * (P + finSum k δ))) := by
    rw [← finSum_add]
    apply finSum_congr
    intro k _
    grind
  rw [hsub, finSum_mul_left]; grind

private theorem sum_asc_nat (m : Nat) :
    2 * finSum m (fun k => (k : Rat)) = (m : Rat) * ((m : Rat) - 1) := by
  induction m with
  | zero => simp [finSum]
  | succ k ih =>
    rw [finSum_succ, rat_nat_add, rat_nat_one]; grind

/--
**Theorem 14b (Constant-Hazard Eviction Closed Form).**
Under constant per-step eviction hazard `q` and constant step growth `g` over `N = m + 1` calls,
the expected cache-eviction tax scales quadratically in `m`:
`(wc - rc) · q · (m·P + g·m·(m - 1)/2)`.
-/
theorem stochastic_eviction_constant_hazard (m : Nat) (P u wc rc wo g q : Rat) (y : Nat → Rat) :
    finSum (m + 1) (stochasticCallCost P u wc rc wo (fun _ => g) y (fun _ => q))
      - finSum (m + 1) (callCost P u wc rc wo (fun _ => g) y)
    = (wc - rc) * q * ((m : Rat) * P + g * ((m : Rat) * ((m : Rat) - 1)) / 2) := by
  rw [stochastic_eviction_tax]
  have h1 :
      finSum m (fun k => q * (P + finSum k (fun _ => g)))
        = q * (finSum m (fun _ => P) + g * finSum m (fun k => (k : Rat))) := by
    rw [finSum_mul_left]
    congr 1
    rw [← finSum_mul_left, ← finSum_add]
    apply finSum_congr
    intro k _
    rw [finSum_const]; grind
  rw [h1, finSum_const]
  have h2 := sum_asc_nat m
  grind

/-! ### Theorem 15: Competence Uncertainty & Silent-Error Ceiling -/

/--
**Theorem 15a (Competence-Uncertainty Fallback Break-Even).**
When a weaker subagent has unknown competence probability `q_ok` (even with 100% fallback
detection and zero silent errors, so parent falls back to inline work `C_in` with probability
`1 - q_ok`), expected cost `C_sub + (1 - q_ok)·C_in` beats staying inline iff `q_ok > C_sub / C_in`.
-/
theorem competence_fallback_breakeven (q_ok C_sub C_in : Rat) (hCin : 0 < C_in) :
    C_sub + (1 - q_ok) * C_in < C_in ↔ q_ok > C_sub / C_in := by
  have h := rat_div_lt_iff (a := C_sub) (b := q_ok) hCin
  constructor
  · intro hyp; exact h.mpr (by grind)
  · intro hyp; have := h.mp hyp; grind

/--
**Theorem 15b (Silent-Error Tolerance Ceiling under Renewal `E[C]/p`).**
If ANY lossy optimization (a weaker scout subagent OR an aggressive lossy output filter such
as RTK) saves `ΔC` on a run of baseline cost `C_p` while introducing a silent failure rate `ε`
(reducing task resolve probability from `p` to `p - ε > 0`), expected cost per resolved task
improves iff the relative silent-error rate is strictly below the fractional bill saving:
`ε / p < ΔC / C_p`.
-/
theorem silent_error_ceiling (C_p ΔC p ε : Rat)
    (hC : 0 < C_p) (hp : 0 < p) (hpe : 0 < p - ε) :
    (C_p - ΔC) / (p - ε) < C_p / p ↔ ε / p < ΔC / C_p := by
  have h := subagent_quality_adjusted_breakeven C_p ΔC p (p - ε) hC hp hpe
  have hsimp : 1 - (p - ε) / p = ε / p := by grind
  rw [hsimp] at h
  exact h

end SubagentCostMath

/-! ### Axiom Audit (must contain ONLY standard Lean axioms, zero `sorryAx`) -/
#print axioms SubagentCostMath.subagent_net_saving
#print axioms SubagentCostMath.subagent_breakeven_turns
#print axioms SubagentCostMath.parallel_fanout_cache_race
#print axioms SubagentCostMath.parent_ttl_expiry_turn_equivalent
#print axioms SubagentCostMath.subagent_quality_adjusted_breakeven
#print axioms SubagentCostMath.stochastic_eviction_tax
#print axioms SubagentCostMath.stochastic_eviction_constant_hazard
#print axioms SubagentCostMath.competence_fallback_breakeven
#print axioms SubagentCostMath.silent_error_ceiling
