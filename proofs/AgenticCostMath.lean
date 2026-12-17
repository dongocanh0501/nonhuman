/-
  AgenticCostMath.lean
  Machine-checked formalization of the mathematics of agentic coder optimization.
  Verified with Lean 4.29.1 core (zero external imports, zero sorry, standard axioms only).
-/

namespace AgenticCostMath

/-! ### Exact rational helpers -/

private theorem rat_nat_add (a b : Nat) : (((a + b : Nat) : Rat)) = (a : Rat) + (b : Rat) :=
  Rat.natCast_add a b

private theorem rat_nat_zero : (((0 : Nat) : Rat)) = 0 := rfl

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

private theorem rat_mul_lt_iff {a b c : Rat} (hc : 0 < c) :
    a * c < b ↔ a < b / c := by
  constructor
  · intro h
    have h1 : 0 < (b - a * c) / c := rat_div_pos (by grind) hc
    have h2 : (b - a * c) / c = b / c - a := by grind
    grind
  · intro h
    have h1 : 0 < (b / c - a) * c := Rat.mul_pos (by grind) hc
    have h2 : (b / c - a) * c = b - a * c := by grind
    grind

private theorem rat_div_le_iff {a b c : Rat} (hc : 0 < c) :
    a / c ≤ b ↔ a ≤ b * c := by
  constructor
  · intro h
    by_cases hlt : b * c < a
    · have : b < a / c := (rat_mul_lt_iff hc).mp hlt
      grind
    · grind
  · intro h
    by_cases hlt : b < a / c
    · have : b * c < a := (rat_mul_lt_iff hc).mpr hlt
      grind
    · grind

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases hx : 0 < x
  · exact Rat.le_of_lt (Rat.mul_pos hx hx)
  · by_cases hx0 : x = 0
    · subst hx0; grind
    · have hneg : 0 < -x := by grind
      have hpos : 0 < (-x) * (-x) := Rat.mul_pos hneg hneg
      grind

private theorem rat_mul_lt_mul_left {a b c : Rat} (hc : 0 < c) :
    c * a < c * b ↔ a < b := by
  constructor
  · intro h
    have h1 : 0 < (c * b - c * a) / c := rat_div_pos (by grind) hc
    have h2 : (c * b - c * a) / c = b - a := by grind
    grind
  · intro h
    have h1 : 0 < c * (b - a) := Rat.mul_pos hc (by grind)
    grind

/-! ### Finite sums over `0 .. n-1` -/

def finSum (n : Nat) (f : Nat → Rat) : Rat :=
  match n with
  | 0 => 0
  | k + 1 => finSum k f + f k

theorem finSum_zero (f : Nat → Rat) : finSum 0 f = 0 := rfl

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

/-! ### Theorem 1: Exact Append-Only Per-Run Cost Equation (Fubini Identity) -/

/--
Per-call API billing on 0-indexed call `k` in an append-only prefix-cached loop:
- Call 0: writes cold fraction `u * P` at `wc`, reads warm `(1 - u) * P` at `rc`, emits `y 0` at `wo`.
- Call `k + 1`: reads `P + Σ_{i=0}^{k-1} δ i` at `rc`, writes new delta `δ k` at `wc`, emits `y (k + 1)` at `wo`.
Here `δ i` is the context increment appended AFTER call `i` (entering the API on call `i + 1`).
-/
def callCost (P u wc rc wo : Rat) (δ y : Nat → Rat) : Nat → Rat
  | 0 => wc * (u * P) + rc * ((1 - u) * P) + wo * y 0
  | k + 1 => rc * (P + finSum k δ) + wc * δ k + wo * y (k + 1)

theorem growth_fubini (m : Nat) (wc rc : Rat) (δ : Nat → Rat) :
    finSum m (fun k => rc * finSum k δ + wc * δ k)
      = finSum m (fun i => δ i * (wc + rc * ((m - 1 - i : Nat) : Rat))) := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [finSum_succ, ih, finSum_succ]
    have hlast : δ m * (wc + rc * ((m + 1 - 1 - m : Nat) : Rat)) = wc * δ m := by
      have h0 : m + 1 - 1 - m = 0 := by omega
      rw [h0, rat_nat_zero]; grind
    rw [hlast]
    have hshift :
        finSum m (fun i => δ i * (wc + rc * ((m + 1 - 1 - i : Nat) : Rat)))
          = finSum m (fun i => δ i * (wc + rc * ((m - 1 - i : Nat) : Rat)))
            + rc * finSum m δ := by
      rw [← finSum_mul_left, ← finSum_add]
      apply finSum_congr
      intro i hi
      have hidx : m + 1 - 1 - i = (m - 1 - i) + 1 := by omega
      rw [hidx, rat_nat_add, rat_nat_one]; grind
    rw [hshift]; grind

/--
**Theorem 1 (Exact Per-Run Cost Equation).**
For any run of `N = m + 1 ≥ 1` calls with zero mid-run cache breaks:
  C = P · (wc·u + rc·(N − u))
    + Σ_{i=0}^{N−2} δ_i · (wc + rc·(N − 2 − i))
    + wo · Σ_{k=0}^{N−1} y_k.
In 1-indexed notation (`i = 1 .. N−1`), each delta appended after call `i` is read `N − 1 − i` times,
and the final call's output `δ_N` is never written to cache.
-/
theorem append_only_cost_identity (m : Nat) (P u wc rc wo : Rat) (δ y : Nat → Rat) :
    finSum (m + 1) (callCost P u wc rc wo δ y)
      = P * (wc * u + rc * (((m + 1 : Nat) : Rat) - u))
        + finSum m (fun i => δ i * (wc + rc * ((m - 1 - i : Nat) : Rat)))
        + wo * finSum (m + 1) y := by
  rw [finSum_succ_shift m (callCost P u wc rc wo δ y), finSum_succ_shift m y]
  have hbody :
      finSum m (fun k => callCost P u wc rc wo δ y (k + 1))
        = finSum m (fun _ => rc * P)
          + finSum m (fun k => rc * finSum k δ + wc * δ k)
          + finSum m (fun k => wo * y (k + 1)) := by
    rw [← finSum_add, ← finSum_add]
    apply finSum_congr
    intro k _
    simp only [callCost]; grind
  rw [hbody, finSum_const, growth_fubini, finSum_mul_left]
  simp only [callCost]
  rw [rat_nat_add, rat_nat_one]; grind

/--
**Corollary 1b (Exact Off-by-One Error).**
Indexing appended deltas as `Σ_{i=1}^{N} δ_i · (wc + rc·(N − i))` instead of
`Σ_{i=1}^{N−1} δ_i · (wc + rc·(N − 1 − i))` overcounts billed cost by exactly
`rc · Σ_{i=1}^{N−1} δ_i + wc · δ_N`.
-/
theorem off_by_one_gap (m : Nat) (wc rc : Rat) (δ : Nat → Rat) :
    finSum (m + 1) (fun i => δ i * (wc + rc * ((m - i : Nat) : Rat)))
      - finSum m (fun i => δ i * (wc + rc * ((m - 1 - i : Nat) : Rat)))
      = rc * finSum m δ + wc * δ m := by
  rw [finSum_succ]
  have hlast : δ m * (wc + rc * ((m - m : Nat) : Rat)) = wc * δ m := by
    have h0 : m - m = 0 := by omega
    rw [h0, rat_nat_zero]; grind
  rw [hlast]
  have hshift :
      finSum m (fun i => δ i * (wc + rc * ((m - i : Nat) : Rat)))
        = finSum m (fun i => δ i * (wc + rc * ((m - 1 - i : Nat) : Rat)))
          + rc * finSum m δ := by
    rw [← finSum_mul_left, ← finSum_add]
    apply finSum_congr
    intro i hi
    have hidx : m - i = (m - 1 - i) + 1 := by omega
    rw [hidx, rat_nat_add, rat_nat_one]; grind
  rw [hshift]; grind

/-! ### Theorem 2: Constant-Growth Closed Form & Exact Linear-to-Quadratic Crossover -/

private theorem sum_desc_nat (m : Nat) :
    2 * finSum m (fun i => ((m - 1 - i : Nat) : Rat)) = (m : Rat) * ((m : Rat) - 1) := by
  induction m with
  | zero => simp [finSum]
  | succ k ih =>
    rw [finSum_succ]
    have hlast : k + 1 - 1 - k = 0 := by omega
    rw [hlast, rat_nat_zero]
    have hshift :
        finSum k (fun i => ((k + 1 - 1 - i : Nat) : Rat))
          = finSum k (fun i => ((k - 1 - i : Nat) : Rat)) + (k : Rat) := by
      have hc : finSum k (fun _ => (1 : Rat)) = (k : Rat) := by
        rw [finSum_const]; grind
      rw [← hc, ← finSum_add]
      apply finSum_congr
      intro i hi
      have hidx : k + 1 - 1 - i = (k - 1 - i) + 1 := by omega
      rw [hidx, rat_nat_add, rat_nat_one]
    rw [hshift, rat_nat_add, rat_nat_one]; grind

/--
**Theorem 2a (Constant-Growth Exact Closed Form).**
Under constant per-call growth `δ_i = g` across `N = m + 1` calls,
the total growth cost is `g·wc·(N − 1) + rc·g·(N − 1)(N − 2) / 2`.
-/
theorem constant_growth_closed_form (m : Nat) (wc rc g : Rat) :
    finSum m (fun i => g * (wc + rc * ((m - 1 - i : Nat) : Rat)))
      = g * wc * (m : Rat) + rc * g * ((m : Rat) * ((m : Rat) - 1)) / 2 := by
  have h1 :
      finSum m (fun i => g * (wc + rc * ((m - 1 - i : Nat) : Rat)))
        = finSum m (fun _ => g * wc) + (rc * g) * finSum m (fun i => ((m - 1 - i : Nat) : Rat)) := by
    rw [← finSum_mul_left, ← finSum_add]
    apply finSum_congr
    intro _ _; grind
  rw [h1, finSum_const]
  have h2 := sum_desc_nat m
  grind

/--
**Theorem 2b (Exact Linear-to-Quadratic Crossover).**
For `N > 1`, `rc > 0`, `g > 0`, quadratic history re-reading exceeds prefix re-reading
iff `N > 2·P / g + 2`.
-/
theorem quadratic_crossover (N P rc g : Rat) (hN : 1 < N) (hrc : 0 < rc) (hg : 0 < g) :
    rc * g * (N - 1) * (N - 2) / 2 > rc * (N - 1) * P ↔ N > 2 * P / g + 2 := by
  have hrcN : 0 < rc * (N - 1) := Rat.mul_pos hrc (by grind)
  have h2 : (0 : Rat) < 2 := by decide
  have h1 : rc * (N - 1) * P < rc * g * (N - 1) * (N - 2) / 2
      ↔ rc * (N - 1) * (2 * P) < rc * (N - 1) * (g * (N - 2)) := by
    rw [← rat_mul_lt_iff h2]
    constructor <;> intro h <;> grind
  have h2' : rc * (N - 1) * (2 * P) < rc * (N - 1) * (g * (N - 2))
      ↔ 2 * P < g * (N - 2) := rat_mul_lt_mul_left hrcN
  have h3 : 2 * P < g * (N - 2) ↔ 2 * P / g < N - 2 := by
    have := rat_div_lt_iff (a := 2 * P) (b := N - 2) hg
    constructor
    · intro h; exact this.mpr (by grind)
    · intro h; have := this.mp h; grind
  constructor
  · intro h; have := h3.mp (h2'.mp (h1.mp h)); grind
  · intro h; exact h1.mpr (h2'.mpr (h3.mpr (by grind)))

/-! ### Theorem 3: Call-vs-Thinking Break-Even -/

theorem marginal_thinking_breakeven (c_call Δh wo η wc rc R : Rat)
    (hph : 0 < wo + η * (wc + rc * R)) :
    c_call - Δh * (wo + η * (wc + rc * R)) > 0
      ↔ Δh < c_call / (wo + η * (wc + rc * R)) := by
  have h := rat_mul_lt_iff (a := Δh) (b := c_call) hph
  constructor
  · intro hyp; exact h.mp (by grind)
  · intro hyp; have := h.mpr hyp; grind

/-! ### Theorem 4: Prefix-Cache Penalty Theorem (History Editing vs Prevention) -/

theorem history_edit_net_saving (p d s R wc rc : Rat) :
    R * rc * (p + d + s) - (rc * p + wc * s + (R - 1) * rc * (p + s))
      = R * rc * d - (wc - rc) * s := by
  grind

theorem history_edit_breakeven (d s R wc rc : Rat) (hrc : 0 < rc) (hd : 0 < d) :
    R * rc * d - (wc - rc) * s > 0 ↔ R > ((wc - rc) / rc) * (s / d) := by
  have hrcd : 0 < rc * d := Rat.mul_pos hrc hd
  have hdiv : ((wc - rc) / rc) * (s / d) = ((wc - rc) * s) / (rc * d) := by grind
  rw [hdiv]
  have h := rat_div_lt_iff (a := (wc - rc) * s) (b := R) hrcd
  constructor
  · intro hyp; exact h.mpr (by grind)
  · intro hyp; have := h.mp hyp; grind

theorem prevention_beats_deletion (d s R wc rc : Rat) :
    (wc + (R - 1) * rc) * d - (R * rc * d - (wc - rc) * s) = (wc - rc) * (d + s) := by
  grind

theorem prevention_strictly_better (d s R wc rc : Rat)
    (hw : rc < wc) (hd : 0 < d) (hs : 0 ≤ s) :
    R * rc * d - (wc - rc) * s < (wc + (R - 1) * rc) * d := by
  have hdiff := prevention_beats_deletion d s R wc rc
  have hpos : 0 < (wc - rc) * (d + s) := Rat.mul_pos (by grind) (by grind)
  grind

/-! ### Theorem 5: Compaction Break-Even & Exact Discrete EOQ Optimality -/

theorem compaction_oneshot_saving (P H K σ R wc rc wo : Rat) :
    R * rc * (P + H) - (rc * (P + H) + wo * σ + rc * P + wc * K + (R - 1) * rc * (P + K))
      = R * rc * (H - K) - (rc * (P + H) + wo * σ + (wc - rc) * K) := by
  grind

theorem compaction_oneshot_breakeven (P H K σ R wc rc wo : Rat)
    (hrc : 0 < rc) (hHK : K < H) :
    R * rc * (H - K) - (rc * (P + H) + wo * σ + (wc - rc) * K) > 0
      ↔ R > (rc * (P + H) + wo * σ + (wc - rc) * K) / (rc * (H - K)) := by
  have hden : 0 < rc * (H - K) := Rat.mul_pos hrc (by grind)
  have h := rat_div_lt_iff (a := rc * (P + H) + wo * σ + (wc - rc) * K) (b := R) hden
  constructor
  · intro hyp; exact h.mpr (by grind)
  · intro hyp; have := h.mp hyp; grind

/--
**Theorem 5b (Exact Periodic Compaction Fixed Cost).**
Exact per-call cycle cost yields `F0 = rc·P + wc·K + wo·σ` (not `(wc − rc)·K`, because the
compaction call also reads `K` at `rc`).
-/
theorem periodic_cycle_per_call (T P K g σ wc rc wo : Rat) (hT : T ≠ 0) :
    (T * rc * P + wc * K + (T - 1) * rc * K
      + rc * g * ((T - 1) * (T - 2) / 2)
      + rc * (P + K + (T - 1) * g) + wo * σ) / T
    = (rc * P + rc * K - rc * g / 2)
      + (rc * P + wc * K + wo * σ) / T
      + (rc * g / 2) * T := by
  grind

theorem eoq_am_gm (F0 rc g T : Rat) (hT : 0 < T) :
    (F0 / T + (rc * g / 2) * T) * (F0 / T + (rc * g / 2) * T) ≥ 2 * F0 * rc * g := by
  have hsq : 0 ≤ (F0 / T - (rc * g / 2) * T) * (F0 / T - (rc * g / 2) * T) := rat_sq_nonneg _
  have hid :
      (F0 / T + (rc * g / 2) * T) * (F0 / T + (rc * g / 2) * T)
        - (F0 / T - (rc * g / 2) * T) * (F0 / T - (rc * g / 2) * T)
      = 2 * F0 * rc * g := by
    grind
  grind

theorem eoq_discrete_step (F0 rc g T : Rat) (hT : 0 < T) (hrc : 0 < rc) (hg : 0 < g) :
    F0 / T + (rc * g / 2) * T ≤ F0 / (T + 1) + (rc * g / 2) * (T + 1)
      ↔ 2 * F0 / (rc * g) ≤ T * (T + 1) := by
  have hTT1 : 0 < T * (T + 1) := Rat.mul_pos hT (by grind)
  have hrcg : 0 < rc * g := Rat.mul_pos hrc hg
  have hdiff : F0 / T - F0 / (T + 1) = F0 / (T * (T + 1)) := by grind
  have h1 : F0 / T + (rc * g / 2) * T ≤ F0 / (T + 1) + (rc * g / 2) * (T + 1)
      ↔ F0 / (T * (T + 1)) ≤ rc * g / 2 := by
    constructor <;> intro h <;> grind
  rw [h1, rat_div_le_iff hTT1, rat_div_le_iff hrcg]
  constructor <;> intro h <;> grind

/-! ### Theorem 6: Exact Mid-Session Model Switching Break-Even -/

theorem model_switch_saving (C_ctx c_other n m wc rc : Rat) :
    let c_call := rc * C_ctx + c_other
    n * c_call - (m * wc * C_ctx + m * c_other + (n - 1) * m * c_call)
      = (1 - m) * n * c_call - m * (wc - rc) * C_ctx := by
  dsimp only; grind

theorem model_switch_breakeven (C_ctx c_call n m wc rc : Rat)
    (hm : m < 1) (hc : 0 < c_call) :
    (1 - m) * n * c_call - m * (wc - rc) * C_ctx > 0
      ↔ n > m * (wc - rc) * C_ctx / ((1 - m) * c_call) := by
  have hden : 0 < (1 - m) * c_call := Rat.mul_pos (by grind) hc
  have h := rat_div_lt_iff (a := m * (wc - rc) * C_ctx) (b := n) hden
  constructor
  · intro hyp; exact h.mpr (by grind)
  · intro hyp; have := h.mp hyp; grind

/-! ### Theorem 7: Renewal Retry Identity (Even When Failed Runs Cost More) -/

theorem expected_retry_cost (p c_s c_f E : Rat) (hp : 0 < p)
    (hrenew : E = p * c_s + (1 - p) * (c_f + E)) :
    E = (p * c_s + (1 - p) * c_f) / p := by
  grind

theorem cost_quality_breakeven (μ α p p' : Rat) (hμ : 0 < μ) (hp : 0 < p) (hp' : 0 < p') :
    (α * μ) / p' < μ / p ↔ α < p' / p := by
  have hpp' : 0 < p * p' := Rat.mul_pos hp hp'
  have h1 : (α * μ) / p' < μ / p ↔ (α * μ) * p < μ * p' := by
    constructor
    · intro h
      have hpos : 0 < (μ / p - (α * μ) / p') * (p * p') := Rat.mul_pos (by grind) hpp'
      have hsimp : (μ / p - (α * μ) / p') * (p * p') = μ * p' - (α * μ) * p := by grind
      grind
    · intro h
      have hpos : 0 < (μ * p' - (α * μ) * p) / (p * p') := rat_div_pos (by grind) hpp'
      have hsimp : (μ * p' - (α * μ) * p) / (p * p') = μ / p - (α * μ) / p' := by grind
      grind
  have h2 : (α * μ) * p < μ * p' ↔ α * p < p' := by
    have := rat_mul_lt_mul_left (a := α * p) (b := p') hμ
    constructor
    · intro h; exact this.mp (by grind)
    · intro h; have := this.mpr h; grind
  rw [h1, h2, rat_mul_lt_iff hp]

/-! ### Theorem 8: Two-Stage Cascade Cost & Quality Identity -/

theorem cascade_cost_breakeven (c1 cv c2 c2' q : Rat) (hc2' : 0 < c2') :
    c1 + cv + q * c2' < c2 ↔ q < (c2 - c1 - cv) / c2' := by
  have h := rat_mul_lt_iff (a := q) (b := c2 - c1 - cv) hc2'
  constructor
  · intro hyp; exact h.mp (by grind)
  · intro hyp; have := h.mpr hyp; grind

theorem cascade_quality_delta (a q π p2_acc p2_esc : Rat) :
    (a * π + q * p2_esc) - (a * p2_acc + q * p2_esc) = a * (π - p2_acc) := by
  grind

end AgenticCostMath

/-! ### Axiom Audit (must contain ONLY standard Lean axioms, zero `sorryAx`) -/
#print axioms AgenticCostMath.append_only_cost_identity
#print axioms AgenticCostMath.off_by_one_gap
#print axioms AgenticCostMath.constant_growth_closed_form
#print axioms AgenticCostMath.quadratic_crossover
#print axioms AgenticCostMath.marginal_thinking_breakeven
#print axioms AgenticCostMath.history_edit_net_saving
#print axioms AgenticCostMath.history_edit_breakeven
#print axioms AgenticCostMath.prevention_beats_deletion
#print axioms AgenticCostMath.prevention_strictly_better
#print axioms AgenticCostMath.compaction_oneshot_saving
#print axioms AgenticCostMath.compaction_oneshot_breakeven
#print axioms AgenticCostMath.periodic_cycle_per_call
#print axioms AgenticCostMath.eoq_am_gm
#print axioms AgenticCostMath.eoq_discrete_step
#print axioms AgenticCostMath.model_switch_saving
#print axioms AgenticCostMath.model_switch_breakeven
#print axioms AgenticCostMath.expected_retry_cost
#print axioms AgenticCostMath.cost_quality_breakeven
#print axioms AgenticCostMath.cascade_cost_breakeven
#print axioms AgenticCostMath.cascade_quality_delta
