# The Science of Agentic Coders: Invariant Axioms, Multi-Agent Economics, and Empirical Laws

> **Scope & Empirical Grounding:** This monograph establishes a model-agnostic scientific foundation for `nonhuman` and agentic coding optimization in general. It integrates **(1)** **352+ controlled empirical runs** (`240` held-out SWE-Bench Pro runs across 5 frontier models and 3 harnesses, `48` Opus pilot runs, `48` Nov 25 DeepSeek runs, `16` `v1.3-rc` negative-ablation runs, and `60+` hidden-security fixture runs; `4,500+` call-level API records), **(2)** **29 machine-checked Lean 4.29.1 theorems** ([`proofs/AgenticCostMath.lean`](../proofs/AgenticCostMath.lean) & [`proofs/SubagentCostMath.lean`](../proofs/SubagentCostMath.lean), verified via `python3 proofs/verify_lean.py` with zero `sorry` and zero external imports), **(3)** reproducible empirical audit and counterfactual replay ([`scripts/audit_science.py`](../scripts/audit_science.py)), and **(4)** foundational systems and scaling-law literature (Prefill/Decode roofline physics, Snell et al., Zhou et al., Anthropic Multi-Agent Systems, Kim/Google/MIT *Scaling Agent Systems*, Manus Context Engineering, and Chroma Context Rot).

---

## Executive Summary

Most advice about optimizing AI coding agents is perishable folklore tied to current model quirks ("use XML tags here", "summarize at 50k tokens", "spawn subagents for everything"). Those heuristics expire every 6 months as models grow smarter, context windows expand, and pricing tables shift.

A durable **Body of Science** separates **model-specific artifacts** from **physical, information-theoretic, and economic invariants** that survive 100× jumps in intelligence. Across our 5-model, 3-harness empirical corpus and formal Lean 4 proofs, five core conclusions govern the field:

1. **Ten Timeless Axioms survive arbitrary intelligence scaling:** Hardware roofline physics (`w_o > w_i > r_c > 0`), append-only prefix causality (`O(N^2)` history growth), POMDP exploration entropy (`r_log = 0.71–0.93` across 4 labs), renewal task cost (`E[C]/p`), entry-prevention dominance, finite attention signal-to-noise, action-space vs. meta-cognitive control separation, marginal thinking break-even, subagent prefix-isolation economics, and centralized ground-truth verification.
2. **Unit token price is an illusion; behavioral token density rules:** On identical SWE-Bench Pro tasks (`h01`–`h16`), GPT-6.3 Astra (`$8/1M` input — `2.67×` pricier per token than Gemini 4 Neon's `$3/1M`) costs **`3.3×` less per resolved task** (`$0.607` vs. `$2.020` under `nonhuman`) because its behavioral token volume is `9.5×` smaller (`71.1k` vs. `673.3k` units).
3. **Subagents are practically constrained by harness fragmentation and competence uncertainty (Theorems 9–15):** Counterfactual replay across `4,500+` real SWE-Bench Pro calls shows that spawning a **cold, same-model subagent** loses money on **`81%–100%`** of exploration blocks on Opus (`0%` wins), Astra (`0%–19%`), and Hydrogen (`0%–22%`). While a **lean, cheap read-only scout** (`μ ≤ 0.5`, `P_sub ≤ 6k`) flips counterfactual wins to `100%` (unless Parent TTL expires, collapsing Opus to `15.6%`), in practice most harnesses lack per-subagent model/effort routing, many providers lack cheaper tiers, and unknown scout competence `q_ok` + silent-error rate `ε` strictly bind viability (`q_ok > C_sub / C_in` and `ε / p < ΔC / C_p`, **Theorems 15a–15b**). Consequently, **deterministic pre-filtering + lean single-agent action-space rules strictly dominate weak-LLM scouting** on harness-agnostic reliability.
4. **Shell output filters (e.g., RTK) face a sharp empirical ceiling (`2%–4.8%` of total bill under `nonhuman`):** Classifying `1,217` real SWE-Bench Pro Bash calls (`r13`) plus Opus 5.5 native tool telemetry shows **`64.5%–67.1%`** of tool-result bytes are incompressible source-code reads (`code_read`), while `pytest`/`git`/`grep` combined account for only **`5.6%–6.9%`** of total bill (`< 8.2%` for *all* tools combined on Opus). Even an idealized `70%` lossless filter saves at most **`3.9%–4.8%`** (`0.4%–0.5%` for a safe `>8KB` spill guard) — leaving almost zero safety margin against silent truncation failures under **Theorem 15b** (`ε / p < 0.048`).
5. **Formal math derives rules offline; pasting it into prompts loses money:** Embedding the proved Lean 4 objective inside `SKILL.md` (`v1.3-rc`) increased cost `+15.6%` (`1.156×`, 95% CI `1.052–1.297`) on DeepSeek 1214, driven `69.3%` by `+21.9%` thinking inflation — echoing Sonnet v1 (`"think in terse notes"` → `+27%` thinking). Control must target *action-space mechanics*, never *meta-reasoning*.
6. **Optimization decomposes into four orthogonal, multiplicative layers:** Model/Effort Routing × Harness/KV-Cache Engineering × Subagent Topology × Behavioral Skill (`nonhuman`). Each layer owns a distinct algebraic term of the master cost equation.

---

## Part I — The Ten Timeless Axioms of Agentic Coding

Every axiom below is derived from **hardware physics, information theory, accounting identities, or stochastic control** — never from a single vendor's current quirks.

### Stratum A — Physical & Economic Invariants

#### Axiom 1 — Asymmetric Generation Physics (`w_o > w_i > r_c > 0`)
In autoregressive sequence generation on modern accelerators, **prefill** (input processing) consists of parallel matrix-matrix multiplications (`GEMM`) with high arithmetic intensity (`FLOPs / Byte` well above the GPU roofline ridge point, compute-bound). **Decode** (output and internal reasoning generation) consists of sequential matrix-vector multiplications (`GEMV`) that must stream model weights and the entire accumulated KV-state from HBM per generated token (memory-bandwidth-bound, arithmetic intensity `< 10 FLOPs/Byte`). Reusing an existing cached KV prefix avoids both recomputing attention prefill and streaming full prefill FLOPs, yet still consumes HBM capacity and memory bandwidth proportional to prefix length.
- **Invariant Law:** Regardless of absolute price drops, relative marginal costs satisfy `w_o > w_i > r_c > 0` (typically `w_o / w_i ∈ [3, 10]` and `r_c / w_i ∈ [0.02, 0.25]`). Generating tokens (especially internal thinking tokens) always carries a structural premium over reading cached state.

#### Axiom 2 — Append-Only Prefix Causality & Quadratic History Tax
An agent run is a causal sequence of `N ≥ 1` model calls. Call `1` sends static prefix `P` (cold fraction `u`, warm `1 - u`). Each step `i ∈ {1, …, N - 1}` appends `δ_i` tokens (tool results, prior reply, and retained thinking `η · h_i`), written once at `w_c` and re-read on every remaining call `i + 1, …, N`. By **Theorem 1** (`append_only_cost_identity` in [`proofs/AgenticCostMath.lean`](../proofs/AgenticCostMath.lean)):

$$
C = \underbrace{P\big(w_c u + r_c(N - u)\big)}_{\text{Linear prefix } O(N)} + \underbrace{\sum_{i=1}^{N-1} \delta_i\big(w_c + r_c(N - 1 - i)\big)}_{\text{Quadratic growth } O(N^2)} + \underbrace{w_o \sum_{k=1}^{N} (o_k + h_k)}_{\text{Generation + thinking}}
$$

Under constant step growth `g`, quadratic history re-reading overtakes static prefix re-reading at exact crossover `N* = 2P/g + 2` (**Theorem 2b**). Every token entering context at turn `i` is taxed `(N - 1 - i)` future times — **early bloat compounds linearly with remaining run length**.
- **Empirical Confirmation (The Front-Loading Law):** Across all held-out `h01`–`h16` call-level records in `results/`, the **first 50% of calls generate `65%–87%` of total quadratic context-growth cost** (`86.6%` Opus, `81.4%` Astra, `70.0%` Hydrogen, `69.7%` Neon baseline).

#### Axiom 3 — Effective Task Cost (`E[C]/p`) & The Price-Per-Token Illusion
A cheaper run that fails forces retries, human debugging, or downstream rework. By the **Renewal Retry Identity** (**Theorem 7**, `expected_retry_cost`), even when failed runs cost strictly more than passing runs (`c_f > c_s`), expected spend to reach one verified success is:

$$
\mathbb{E}[C_{\text{task}}] = \frac{p \cdot c_s + (1 - p) \cdot c_f}{p} = \frac{\mathbb{E}[C]}{p}
$$

Two corollaries are timeless:
1. **Quality-Cost Tradeoff Bound (`cost_quality_breakeven`):** An optimization that multiplies per-run cost by `α < 1` lowers true task cost if and only if `α < p' / p`.
2. **The Price-Per-Token Illusion:** Unit API price (`$/1M`) is meaningless without multiplying by the model×harness behavioral token footprint. Furthermore, **Failure Tax (`c_f / c_s > 1`)** is structural because failing agents thrash in debugging loops before terminating (`1.62×` pooled on DeepSeek 1214, up to `1.93×` baseline; `1.23×` pooled on Astra).

---

### Stratum B — Information & Environment Invariants

#### Axiom 4 — Task-Intrinsic Exploration Entropy Floor (POMDP Bound)
Software engineering is a **Partially Observable Markov Decision Process (POMDP)**. No matter how intelligent a model becomes, repository layout, undocumented runtime state, external dependency contracts, and test failures are *unobserved environmental entropy* that cannot be deduced from weights alone. Any sound agent must spend at least a minimum observation budget `D_req > 0` and minimum causal verification rounds `N_min ≥ 2` (observe → act → verify).
- **Empirical Confirmation:** Across 5 frontier models from 4 different labs and 3 different harnesses on `h01`–`h16`, per-task log-costs correlate at **`r_log = 0.712` to `0.927`** (`R² = 51%–86%`). Intelligence moves an agent closer to the POMDP floor by pruning *redundant* queries, never to zero.

#### Axiom 5 — Entry-Prevention Strictly Dominates Retroactive Deletion & Compaction
Removing `d` unwanted tokens from history after `s` subsequent tokens have already been appended breaks the prefix cache on `s`, yielding net saving `R·r_c·d − (w_c − r_c)·s`. Preventing those `d` tokens from entering context in the first place saves `(w_c + (R − 1)·r_c)·d`. By **Theorem 4** (`prevention_beats_deletion`), prevention strictly dominates retroactive deletion by the exact margin:

$$
\Delta_{\text{prevent} - \text{delete}} = (w_c - r_c)(d + s) > 0 \quad (\forall\, w_c > r_c,\; d > 0,\; s \ge 0)
$$

Moreover, prevention incurs **zero compaction summarization cost** (`w_o · σ = 0`) and **zero information loss** (`Δp = 0`). Bounded reads, quiet test flags (`-q | tail -n 30`), and targeted grep strictly dominate post-hoc context trimming at *every* intelligence level.

#### Axiom 6 — Finite Attention Signal-to-Noise & Context Rot
Even as nominal context limits expand (`200k → 1M → 100M`), attention over a finite representation space is a **zero-sum probability simplex** (`Σ α_j = 1`). Injecting high-entropy noise (full logs, stale failed attempts, irrelevant files, verbose narration) dilutes signal-to-noise and induces **Context Rot** (Chroma empirical benchmarks showing sharp reasoning/retrieval degradation well below technical limits).
- **Dual Benefit:** Keeping context lean simultaneously shrinks billed cost `C` *and* protects resolve probability `p`. On GPT-6.3 Astra, `nonhuman` cut runs exceeding `50k` context from **`50.0%` down to `0.0%`** while raising resolve rate from `14/16` to `15/16` (`-42.0%` cost).

---

### Stratum C — Control-Theoretic & Behavioral Invariants

#### Axiom 7 — Action-Space Control vs. Meta-Cognitive Interference
An agent's policy maps context to **(a) latent reasoning (`h_k`)** and **(b) observable tool/edit actions (`a_k`)**. Controlling a model via crisp, direct **action-space imperatives** (batch independent reads, edit once, verify once, cap tool output, never cut security guards) consistently shrinks `N`, `δ_i`, and total cost across all 5 frontier models (`-18%` to `-42%`). Conversely, prompting a reasoning model with **meta-cognitive directives about its own thinking or optimization formulas** causes **analytical priming / Goodhart interference** — occupying the latent reasoning channel itself.
- **Dual Empirical Proof:**
  1. *Sonnet v1 fixtures* ([`results/MODEL.md`](../results/MODEL.md)): Adding `"think in terse notes"` cut visible output `-19%` but inflated thinking **`+27%`** (`12.9k → 16.4k`), erasing almost the entire gain (`0.985×` net).
  2. *DeepSeek 1214 `v1.3-rc` ablation* ([`results/ablation_v13_math/RESULT.md`](../results/ablation_v13_math/RESULT.md)): Adding the proved Lean 4 objective (`+143` tok) — *despite an explicit guard forbidding extra thinking* — spiked thinking **`+21.9%`** (`25.6k → 31.2k`, `69.3%` of the `+15.6%` cost regression) and lost 1 resolved task (`12/16` vs `13/16`), with `0/16` traces ever quoting the formula literally.
- **Invariant Law:** Formal mathematics is an **offline design instrument** (for deriving skills, harness policies, and routers), not an online prompt payload.

#### Axiom 8 — Marginal Thinking Break-Even & Overthinking Non-Monotonicity
By **Theorem 3** (`marginal_thinking_breakeven`), trading one eliminated API call (saving `c_call`) for `Δh` additional thinking tokens saves money if and only if:

$$
\Delta h < \frac{c_{\text{call}}}{w_o + \eta(w_c + r_c R)}
$$

where `η ∈ {0, 1}` indicates whether thinking persists in context. Worse, accuracy as a function of thinking length `p(h)` is **non-monotonic** (Snell et al. 2024; Zhou et al. *When More Thinking Hurts*): past task-specific saturation, extra reasoning causes *negative flips* while compounding both `w_o` and `r_c R`. Observed live on DeepSeek `h04` (`v1.3-rc`): calls dropped `53 → 40` (`-13` calls), yet thinking surged `77.2k → 105.8k` (`+28.6k`), turning a 13-call reduction into a **`+11.8%` net cost increase**.

---

### Stratum D — Multi-Agent & System-Boundary Invariants

#### Axiom 9 — The Prefix-Isolation vs. Prefix-Duplication Law of Subagents
A subagent is a **context firewall** with a **prefix setup fee**. Delegating exploration isolates bulky intermediate observations (`Δ_raw`) from polluting the parent's `R` remaining turns (returning only compressed summary `ρ · Δ_raw`), and optionally exploits **model-tier arbitrage** (`μ < 1`). However, it pays a subagent prefix tax (`μ · P_sub`), orchestration overhead, potential **parent cache-TTL expiry** (`(w_c − r_c) C_p`), and handoff information loss. Subagents are **economically conditional, never unconditionally optimal** — derived completely in Part III.

#### Axiom 10 — Centralized Ground-Truth Verification & Capability Saturation
In multi-agent coding systems, **verification topology governs error scaling**, not agent count. Kim et al. (Google Research / DeepMind / MIT, *Towards a Science of Scaling Agent Systems*, *Nature Machine Intelligence*) established two laws across model families:
1. **Topology Error Amplification:** Independent, unverified parallel agents amplify errors up to **`17.2×`**, whereas centralized coordination/verification caps amplification at **`4.4×`**.
2. **Capability Saturation:** Once single-agent baseline capability exceeds ~`45%` on tightly coupled sequential tasks, adding peer agents degrades performance by **`-39%` to `-70%`** due to coordination tax and context fragmentation.
- **Coding-Specific Corollary:** Software engineering possesses deterministic, low-cost **executable oracles** (compilers, typecheckers, unit tests, linters). Multi-agent collaboration dominates single-agent execution only when decoupled across **high-compression read-only scouting**, **file-disjoint parallel worktrees**, or **adversarial verification grounded in executable oracles**.

---

### The 100× Future-Proofing Stress Test Matrix

| # | Axiom | 100× Smarter Model | 10× Cheaper API | 100M Context Window | Linear / Sub-Quadratic State Arch | Classification |
|---|---|---|---|---|---|---|
| **A1** | Asymmetric Generation (`w_o > w_i > r_c`) | **Holds** (HBM bandwidth physics unchanged) | **Holds** (ratios survive absolute price cuts) | **Strengthens** (larger KV state worsens decode BW) | *Weakens* (`r_c → 0` if fixed-size recurrent state, `w_o > w_i` still holds) | **Hardware Law** |
| **A2** | Append-Only Quadratic Tax (`O(N^2)`) | **Holds** (`N` shrinks toward `N_min`, per-turn law exact) | **Holds** (exact accounting identity) | **Strengthens** (higher ceiling allows deeper quadratic blowup) | *Shifts to `O(N)`* if state size is constant `O(1)` | **KV-Cached Law** |
| **A3** | Renewal Cost `E[C]/p` & Unit-Price Illusion | **Holds** (`p → 1` shifts focus to `c_s`, retries still follow renewal) | **Holds** (scale-invariant ratio) | **Holds** | **Holds** (architecture-independent probability theorem) | **Mathematical Law** |
| **A4** | POMDP Exploration Entropy Floor | **Holds** (environment state cannot be deduced without observation) | **Holds** | **Holds** | **Holds** (Shannon information lower bound) | **Information Law** |
| **A5** | Prevention Beats Deletion `(w_c−r_c)(d+s)` | **Holds** | **Holds** | **Holds** | **Holds** (even if `w_c = r_c`, prevention still saves `w_o σ` & `Δp`) | **Strict Dominance** |
| **A6** | Finite Attention SNR / Context Rot | *Softens* (higher effective ctx), **never vanishes** (finite repr + conflicting signals) | **Holds** | **Critical** (bigger window = more room for noise) | **Strengthens** (fixed-size recurrent states compress/forget even faster) | **Information Law** |
| **A7** | Action-Space vs. Meta-Cognitive Control | **Holds** (stronger reasoning = stronger analytical priming when given math/meta goals) | **Holds** | **Holds** | **Holds** (behavioral policy invariant) | **Control Law** |
| **A8** | Thinking Break-Even & Overthinking | **Holds** (smarter models still hit diminishing returns on easy sub-steps) | **Holds** (depends on ratios `w_o / r_c`) | **Holds** | **Holds** (`w_o` still governs `Δh` cost) | **Economic Law** |
| **A9** | Subagent Prefix-Isolation vs. Duplication | **Holds** (smarter single agent raises bar for spawning) | **Holds** | **Holds** (prefix tax & context rot remain) | **Holds** (cold state rebuild & compression `ρ` remain) | **Systems Law** |
| **A10** | Centralized Oracle Verification & Saturation | **Strengthens** (saturation arrives *earlier* as single agents get smarter) | **Holds** | **Holds** | **Holds** (distributed-systems & error-propagation law) | **Distributed Law** |

> **Key Takeaway on Future-Proofing:** As models get 100× smarter, **Axioms A3, A4, A5, A7, A9, and A10 grow *more* binding, not less.** Smarter single agents shrink `N` toward the POMDP floor, raising the threshold for subagent spawning (A9/A10), while stronger internal reasoning increases sensitivity to overthinking and meta-cognitive priming (A7/A8).

---

## Part II — Complete Empirical Synthesis of the `nonhuman` Corpus

### 1. Five-Model Master Benchmark on Held-Out SWE-Bench Pro (`h01`–`h16`, 240 Runs)

All five models were evaluated on the identical 16 held-out Python tasks (`6 ansible`, `6 openlibrary`, `4 qutebrowser`), zero-network Docker containers, purged git history, and `16/16` passing gold-patch controls:

| Model × Harness | Unit Price (`in / cr / out` per 1M) | Regime (`N` vs `N*`) | Base → `nonhuman` Cost (`95% CI`) | `nonhuman` vs Ponytail | Calls (`B → NH`) | Think/run (`B → NH`) | Resolved (`B / PT / NH`) | **True `E[C]/p` USD (`B → NH`)** |
|---|---|---|---|---|---|---|---|---|
| **Claude Opus 5.5** *(Claude Code)* | `$5 / $0.25 / $25`* (`cw 1.25×`) | **Linear / Prefix** (`13.7 < 33.9`) | `216.2k → 176.6k` (**`0.816×`**, `0.76–0.88`) | `0.847×` | `13.7 → 11.2` | `5.5k → 5.4k` | `16 / 16 / 16` | `$1.081 → $0.883` (`-18.4%`) |
| **Gemini 4 Neon XHigh** *(Antigravity)* | `$3 / $0.15 / $15` | **Deep Quadratic + Think** (`28.2 > 7.3`) | `879.3k → 673.3k` (**`0.766×`**, `0.72–0.81`) | `0.874×` | `28.2 → 20.6` | `83.0k → 67.5k` | `16 / 16 / 16` | `$2.638 → $2.020` (`-23.4%`) |
| **Gemini 4 Hydrogen XHigh** *(Antigravity)* | `$1.50 / $0.075 / $7.50` | **Hybrid Quad + Think** (`24.6 > 11.5`) | `577.8k → 408.7k` (**`0.707×`**, `0.65–0.77`) | `0.843×` | `24.6 → 17.1` | `41.3k → 33.2k` | `16 / 16 / 16` | `$0.867 → $0.613` (`-29.3%`) |
| **DeepSeek V4.1 Flash-1214** *(Claude Code `--bare`)* | `$0.30 / $0.006 / $1.20` | **Reasoning-Dominated** (`50%` think) | `296.2k → 206.2k` (**`0.696×`**, `0.57–0.81`) | `0.933×` | `32.6 → 24.7` | `37.4k → 25.6k` | `12 / 11 / 13` | `$0.118 → $0.076` (**`-35.7%`**) |
| **GPT-6.3 Astra High** *(Codex CLI)* | `$8 / $0.40 / $40` (`≤272k`) | **Quadratic Growth** (`20.6 > 12.1`) | `122.6k → 71.1k` (**`0.580×`**, `0.49–0.68`) | `0.598×` | `20.6 → 16.5` | `2.1k → 1.4k` | `14 / 14 / 15` | `$1.121 → $0.607` (**`-45.9%`**) |

*\*Opus 5.5 base input shown at `$5/1M` reference scale; all relative ratios (`0.816×`) are exact and price-scale invariant. Controlled security fixtures (`py, ts, rs, c`, `n=3`) additionally verified `513/516` exact security-test retention on both Opus 5.5 (`0.78×` cache-normalised) and Neon XHigh (`0.766×`, `12/12` cheaper).*

### 2. Three Empirical Cost Regimes & 4-Channel Savings Attribution

Mining the exact billing channels (`uncached in+cw`, `cache read cr`, `visible output`, `thinking`) explains **how a single 700-token operational skill achieves `-18%` to `-42%` savings across radically different model architectures**:

| Model | Cost Regime | Total Saved (`k` units) | Share: Uncached (`in+cw`) | Share: Cache Read (`cr`) | Share: Visible Out | Share: Thinking (`h_k`) | `think/call` Shift | `vis/call` Shift |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Opus 5.5** | Prefix / Output Bound | `39.7k` (`-18.4%`) | `21.6%` | `32.4%` | **`44.3%`** | `1.7%` | `405 → 484` (`+19%`) | `798 → 662` (`-17%`) |
| **Astra High** | Quadratic Growth Bound | `51.5k` (`-42.0%`) | **`42.2%`** | **`33.9%`** | `17.5%` | `6.4%` | `101 → 86` (`-15%`) | `309 → 275` (`-11%`) |
| **Hydrogen XHigh** | Hybrid (Cache + Think) | `169.1k` (`-29.3%`) | **`50.8%`** | `20.6%` | `4.8%` | `23.8%` | `1,681 → 1,940` (`+15%`) | `579 → 736` (`+27%`) |
| **Neon XHigh** | Heavy Reasoning + Growth | `205.9k` (`-23.4%`) | `22.5%` | **`34.1%`** | `5.9%` | **`37.6%`** | `2,937 → 3,273` (`+11%`) | `657 → 783` (`+19%`) |
| **DeepSeek 1214** | Reasoning-Dominated | `90.0k` (`-30.4%`) | `11.5%` | `17.9%` | `18.3%` | **`52.4%`** | `1,147 → 1,035` (`-10%`) | `473 → 457` (`-3%`) |

### 3. Six Deep-Mined Empirical Laws Hidden in the Raw Call Logs

1. **The Quadratic Leverage Signature (`calls` vs. `cr`):** Across every model, cutting calls shrinks cache-read tokens **super-linearly**: Neon `calls 0.730× → cr 0.552×` (`≈ 0.730²`); DeepSeek `0.758× → 0.619×`; Astra `0.802× → 0.515×` (super-quadratic because `nonhuman` also cut per-step growth `g` by `-39.9%`).
2. **The Batching Work-Conservation Law:** On Opus (`g: 3.04k → 3.11k`), Hydrogen (`4.66k → 5.16k`), and Neon (`6.78k → 7.20k`), per-step context growth and per-call output *rose* slightly under `nonhuman` because batching packs the same mandatory reads/edits (`D_req`) into fewer round-trips. Total cost still fell `-18%` to `-29%` because eliminating calls removed entire prefix reads, quadratic multipliers, and redundant thinking cycles. By contrast, **Astra** slashed `g` (`2.07k → 1.24k`, `-39.9%`) via terse tool outputs, explaining why `nonhuman` beat Ponytail (`0.580×` vs `0.970×`) so decisively on Codex.
3. **The Stochastic Implicit-Cache Eviction Tax (Gemini Hydrogen Discovery):** Idealized zero-break append-only accounting predicts `0.780×` on Hydrogen, yet actual billed cost achieved **`0.707×`**. Per-call inspection of [`results/real_gemini_hydrogen/billed_calls.csv`](../results/real_gemini_hydrogen/billed_calls.csv) uncovered **`52` mid-run cache drops `>1k` tokens** and **`22` full `cr == 0` resets** (`37.3%` of steps had partial/full cache misses), adding a **`+14.96%` eviction tax to baseline** (`25` drops) vs. only **`+6.22%` to `nonhuman`** (`7` drops). Shorter runs with smaller context earn an extra **super-linear reliability dividend** on implicit-cache infrastructure (formalized in **Theorem 14**).
4. **The Front-Loading Law:** Across all held-out `h01`–`h16` call-logged runs, the first 50% of calls generate **`65%–87%` of total growth cost** (`Opus 86.6%`, `Astra 81.4%`, `Hydrogen 70.0%`, `Neon 69.7%`).
5. **The Pareto Tail & Failure Tax:** The hardest 25% (`4/16`) of tasks consume **`37%–62%`** of total benchmark spend across all 5 models (`Opus 41%`, `Neon 38%–40%`, `Hydrogen 37%`, `Astra 37%–39%`, `DeepSeek 53%–62%`). Whenever tasks fail, failed runs cost **`1.23×` (Astra) to `1.62×` (DeepSeek 1214 pooled; `1.93×` baseline)** more than passing runs (`35.0` vs `25.9` calls; `41.9k` vs `25.3k` thinking on DeepSeek). Notably, `nonhuman` compressed DeepSeek's failure tax from **`1.93× → 1.06×`** by curbing runaway thrashing loops.
6. **Harness Prefix Weight Shapes Optimization Headroom:** Static harness prefix `ctx0` spans a **`9.4×` range** across identical tasks: DeepSeek `--bare` (`5.1k`) < Codex CLI (`10.4k`) < Antigravity (`17.8k–22.2k`) < Claude Code (`48.5k`). A `48.5k` prefix keeps short runs (`N = 13.7`) in the linear regime (`N < N* = 33.9`) and makes cold-start subagents brutally expensive unless prefix-shared.

---

## Part III — The Mathematical Theory of Subagents & Multi-Agent Delegation

Single-agent optimization (`nonhuman v1.2`) attacks `N`, `δ_i`, and `o_k` inside one context window. What happens when an agent or harness introduces **subagents**?

### 1. Exact Closed-Form Delegation Economics (Lean 4 Theorems 9–15)

Consider a parent agent at context size `C_p` with `R` turns remaining after an exploratory or modular sub-task `S`. Compare:
- **Option A (Inline Execution):** The parent executes `k` calls inside its own context, incurring raw observation growth `Δ_raw` and internal work cost `C_work`, then re-reads `Δ_raw` across all `R` remaining turns:
  $$C_{\text{inline}} = k \cdot r_c C_p + C_{\text{work}} + R \cdot r_c \Delta_{\text{raw}}$$
- **Option B (Subagent Delegation):** The parent spends `1` orchestration call (brief `b`, output `y_orch`) and receives a compressed result `σ = ρ · Δ_raw` (`ρ ∈ (0, 1]` is the compression ratio), re-reading `b + ρ · Δ_raw` over `R` turns. The subagent runs `m` calls at relative model price `μ = \text{price}_{\text{sub}} / \text{price}_{\text{parent}}` with prefix `P_sub` (cold share `u_s`), internal work `C_work,sub`, and wall-clock duration `τ_sub`. If `τ_sub > \text{TTL}_{\text{parent}}` (`ttl = 1`), the parent pays a full KV-cache rewrite penalty `(w_c − r_c) C_p` upon wake-up:
  $$C_{\text{sub}} = r_c C_p + w_c(b + \rho\Delta_{\text{raw}}) + w_o y_{\text{orch}} + R \cdot r_c(b + \rho\Delta_{\text{raw}}) + \mu P_{\text{sub}}\big(w_c u_s + r_c(m - u_s)\big) + \mu C_{\text{work,sub}} + \text{ttl}\cdot(w_c - r_c)C_p$$

All nine theorems below are formally machine-checked in Lean 4.29.1 in [`proofs/SubagentCostMath.lean`](../proofs/SubagentCostMath.lean):

#### Theorem 9 (`subagent_net_saving` — Exact 6-Term Subagent Cost Identity)
$$
\Delta C_{\text{sub}} \equiv C_{\text{inline}} - C_{\text{sub}} = \underbrace{R \cdot r_c \big((1-\rho)\Delta_{\text{raw}} - b\big)}_{\text{(1) Pollution-Avoidance Tail}} + \underbrace{(k - 1) r_c C_p}_{\text{(2) Parent Amortization}} + \underbrace{\big(C_{\text{work}} - \mu C_{\text{work,sub}}\big)}_{\text{(3) Model-Tier Arbitrage}} - \underbrace{\mu P_{\text{sub}}\big(w_c u_s + r_c(m - u_s)\big)}_{\text{(4) Subagent Prefix Tax}} - \underbrace{\big(w_c(b + \rho\Delta_{\text{raw}}) + w_o y_{\text{orch}}\big)}_{\text{(5) Handoff Overhead}} - \underbrace{\text{ttl}\cdot(w_c - r_c)C_p}_{\text{(6) Parent TTL Penalty}}
$$

#### Theorem 10 (`subagent_breakeven_turns` — Exact Remaining-Turn Threshold)
Whenever net context compression is positive (`(1 − ρ) Δ_raw > b`), delegating strictly saves tokens if and only if remaining parent turns exceed:

$$
R > R^* = \frac{F_{\text{gap}}}{r_c\big((1-\rho)\Delta_{\text{raw}} - b\big)}
$$

where `F_gap = μ·P_sub(w_c u_s + r_c(m − u_s)) + w_c(b + ρΔ_raw) + w_o y_orch + ttl·(w_c − r_c)C_p − (k − 1)r_c C_p − (C_work − μ C_work,sub)`.

#### Theorem 11 (`parallel_fanout_cache_race` — Simultaneous Cold-Start Penalty)
Launching `M` parallel subagents sharing prefix `P_sub` simultaneously (before the first request streams its initial chunk and commits KV state) wastes an exact penalty over 1-TTFT staggering:

$$
\Delta C_{\text{race}} = (M - 1)(w_c - r_c) P_{\text{sub}}
$$

*Example:* Fanning out `M = 6` Claude Code subagents simultaneously (`P_sub = 48.5k`, `w_c = 1.25`, `r_c = 0.05`) burns **`291k` wasted base-input units** before turn 2 even begins. Staggering siblings by 1 TTFT (~`1–2s`) eliminates this tax completely.

#### Theorem 12 (`parent_ttl_expiry_turn_equivalent` — The TTL Cliff)
A single parent cache expiration while blocked on a slow subagent costs `(w_c − r_c) C_p`, equivalent to **reading the entire parent context for `T_eq` turns**:

$$
T_{\text{eq}} = \frac{w_c - r_c}{r_c}
$$

- **Anthropic explicit cache (`1.25 / 0.05`):** **`24.0` full parent turns** wiped out by ONE 5-minute TTL miss.
- **Gemini / OpenAI implicit cache (`1.00 / 0.05`):** **`19.0` full parent turns** wiped out.
- **DeepSeek Peak (`1.00 / 0.02`):** **`49.0` full parent turns** wiped out.
- **GLM-5.4 (`1.00 / 0.186`):** **`4.4` parent turns** (smaller multiplier, while high `r_c` makes isolation pay off far faster).

#### Theorem 13 (`subagent_quality_adjusted_breakeven` — Coupling Delegation with `E[C]/p`)
If delegating shifts task success probability from `p` to `p'`, expected cost per resolved task `E[C]/p` improves if and only if:

$$
\frac{\Delta C_{\text{sub}}}{C_{\text{parent}}} > 1 - \frac{p'}{p}
$$

#### Theorem 14a & 14b (`stochastic_eviction_tax`, `stochastic_eviction_constant_hazard`)
When step `k + 1` suffers implicit-cache eviction with probability `q_k` (re-billing `P + Σ_{i<k} δ_i` at `w_c` instead of `r_c`), the exact expected surcharge above Theorem 1 is:

$$
\Delta C_{\text{evict}} = (w_c - r_c) \sum_{k=0}^{N-2} q_k \left(P + \sum_{i=0}^{k-1} \delta_i\right) \xrightarrow[\delta_i = g]{q_k = q} (w_c - r_c)\,q\left((N - 1)P + \frac{g(N - 1)(N - 2)}{2}\right)
$$

Cutting turns `N` and context growth `g` shrinks stochastic eviction spend quadratically in `N` (and cubically whenever per-step hazard `q_k` itself rises with turn latency or context size), explaining why `nonhuman` cut Gemini Hydrogen's eviction surcharge from `+14.96%` down to `+6.22%`.

#### Theorem 15a & 15b (`competence_fallback_breakeven`, `silent_error_ceiling` — Why Cheap Scouts & Lossy Filters Fail in Practice)
Even when a cheaper tier (`μ < 1`) exists on a given harness and provider, the main agent **cannot observe a priori** whether the weaker model has sufficient domain/codebase expertise (`q_ok`) for a specific subtask. Two strict bounds govern *any* uncertain delegation or lossy output filter:

1. **Detected Fallback Bound (`competence_fallback_breakeven`):** Even with 100% detection of incomplete scout output (falling back to inline cost `C_in` with probability `1 − q_ok`, zero silent errors), delegation beats staying inline if and only if:
   $$C_{\text{sub}} + (1 - q_{\text{ok}}) C_{\text{in}} < C_{\text{in}} \iff q_{\text{ok}} > \frac{C_{\text{sub}}}{C_{\text{in}}}$$
2. **Silent-Error Ceiling (`silent_error_ceiling`):** If a weaker subagent *or* an aggressive lossy output filter (such as RTK) saves `ΔC` on a run of baseline cost `C_p` while introducing a silent failure probability `ε` (`p → p − ε > 0`), renewal cost `E[C]/p` improves if and only if:
   $$\frac{C_p - \Delta C}{p - \varepsilon} < \frac{C_p}{p} \iff \frac{\varepsilon}{p} < \frac{\Delta C}{C_p}$$

> **Practical Implication (Why Subagent Cost Optimization Is Mostly a Harness Trap):** In production, many harnesses cannot pick a separate subagent model or reasoning effort, single-tier providers lack a `μ ≪ 1` tier, and `q_ok` is unobservable. Thus Theorems 9–15 function in practice less as a prescription to "spawn subagents for savings" and more as a **formal boundary condition showing why naive subagent spawning loses money** unless harness-level prefix stripping, TTL keepalive, and oracle-verified outputs are all engineered together.

---

### 2. Empirical Counterfactual Replay on 4,500+ Real SWE-Bench Pro Calls

Running `python3 scripts/audit_science.py` replays every 4-turn early/mid exploration block (`Δ_raw ≥ 2k`, `k = 4`, brief `b = 500`) across all held-out baseline trajectories of **Opus 5.5, Hydrogen, Neon, and Astra** — plus re-priced under **GLM-5.4 (`r_c = 0.186`)** — measuring `% of blocks saving money` and `mean net saving (k base-input units)`:

| Model × Pricing | Subagent Architecture | `ρ = 0.05` *(20:1)* | `ρ = 0.15` *(7:1)* | `ρ = 0.30` *(3.3:1)* | With Parent TTL Expiry (`ρ = 0.15`) |
|---|---|---:|---:|---:|---:|
| **Opus 5.5 (CC)** (`ctx0=48.5k, rc=0.05`) | Same-Model Cold (`μ=1.0, P=48.5k`) | **`0.0%`** (`-56.2k`) | **`0.0%`** (`-58.4k`) | **`0.0%`** (`-61.7k`) | `0.0%` |
| | Same-Model Warm (`μ=1.0, u_s=0`) | `40.6%` (`+2.0k`) | `37.5%` (`-0.2k`) | `9.4%` (`-3.6k`) | `0.0%` |
| | Mid-Tier Scout (`μ=0.5, P=6k`) | **`100.0%`** (`+32.3k`) | **`100.0%`** (`+30.1k`) | **`100.0%`** (`+26.7k`) | — |
| | **Lean Cheap Scout (`μ=0.2, P=4k`)** | **`100.0%`** (`+50.3k`) | **`100.0%`** (`+48.0k`) | **`100.0%`** (`+44.7k`) | **Crashes to `15.6%` (`-28.5k`)** |
| **Hydrogen (AG)** (`ctx0=22.2k, rc=0.05`) | Same-Model Cold (`μ=1.0, P=22.2k`) | `21.9%` (`-7.6k`) | `9.4%` (`-11.1k`) | `0.0%` (`-16.3k`) | — |
| | Same-Model Warm (`μ=1.0, u_s=0`) | `100.0%` (`+13.5k`) | `100.0%` (`+10.0k`) | `81.2%` (`+4.8k`) | — |
| | **Lean Cheap Scout (`μ=0.2, P=4k`)** | **`100.0%`** (`+50.2k`) | **`100.0%`** (`+46.8k`) | **`100.0%`** (`+41.5k`) | Drops to `50.0%` (`+6.8k`) |
| **Neon (AG)** (`ctx0=17.8k, rc=0.05`) | Same-Model Cold (`μ=1.0, P=17.8k`) | `68.8%` (`+12.0k`) | `56.2%` (`+6.0k`) | `37.5%` (`-3.0k`) | — |
| | Same-Model Warm (`μ=1.0, u_s=0`) | `100.0%` (`+29.0k`) | `100.0%` (`+23.0k`) | `90.6%` (`+14.0k`) | — |
| | **Lean Cheap Scout (`μ=0.2, P=4k`)** | **`100.0%`** (`+93.4k`) | **`100.0%`** (`+87.4k`) | **`100.0%`** (`+78.4k`) | Drops to `78.1%` (`+39.8k`) |
| **Astra (Codex)** (`ctx0=10.4k, rc=0.05`) | Same-Model Cold (`μ=1.0, P=10.4k`) | `18.8%` (`-4.7k`) | `3.1%` (`-6.5k`) | `0.0%` (`-9.1k`) | — |
| | Same-Model Warm (`μ=1.0, u_s=0`) | `93.8%` (`+5.2k`) | `87.5%` (`+3.4k`) | `62.5%` (`+0.8k`) | — |
| | **Lean Cheap Scout (`μ=0.2, P=4k`)** | **`100.0%`** (`+22.0k`) | **`100.0%`** (`+20.3k`) | **`100.0%`** (`+17.7k`) | Drops to `53.1%` (`-1.0k`) |
| **GLM-5.4 Pricing** (`rc=0.186`, Astra/Neon) | Same-Model Cold (`μ=1.0, P=ctx0`) | **`87.5% / 100%`** *(at `ρ=0.10`)* | — | — | **Even with TTL: `100%` wins** |

> **Core Subagent Finding:**
> 1. **Default harness subagents (Same-Model + Full Prefix `ctx0` + Cold Start) lose money (`0%–22%` wins on Opus, Astra, and Hydrogen)** — even assuming 20:1 compression and zero error amplification.
> 2. **Two architectural changes invert economics to a `100%` universal win:** stripping subagent prefix to a lean read-only profile (`P_sub ≤ 4–6k`) on a cheap/fast tier (`μ ≤ 0.2–0.5`), OR warm prefix sharing (`u_s = 0`).
> 3. **One harness bug ruins everything:** letting a subagent exceed the parent's cache TTL (`>5 min`) collapses Opus's `100%` win rate straight down to **`15.6%`** (`-28.5k` mean loss at `ρ = 0.15`).

---

### 3. The Two Separable Rationales for Subagents

Confusing **token-saving isolation** with **wall-clock parallelism** drives most poor multi-agent engineering:

1. **Rationale 1 — Token-Saving Isolation (`ΔC_sub > 0`):** Spawn a **lean, cheap, read-only scout** (`μ ≤ 0.3`, `P_sub ≤ 5k`, `τ_sub < TTL_parent`) when an exploration/log-analysis block has high raw volume (`Δ_raw ≫ b`), high compression (`ρ ≤ 0.2`), and many parent turns remaining (`R > R*`), OR when parent context `C_p` is approaching Context Rot (`>60k`).
2. **Rationale 2 — Wall-Clock Buying (`ΔC_sub < 0`, `ΔT > 0`):** Spawn `M` parallel same-tier workers on **file-disjoint, independently verifiable worktrees** when Amdahl's speedup `ΔT = T_seq · f_p · (1 − 1/M)` exceeds the extra token spend (`V_time · ΔT > |ΔC_sub|`). Always stagger launches by 1 TTFT (Theorem 11) and verify centrally via executable tests (Axiom 10).

```mermaid
flowchart TD
    S["Sub-task S at Parent Context C_p with R Turns Remaining"] --> Q1{"File-disjoint parallel work where wall-clock value exceeds extra cost?"}
    Q1 -- "Yes (Buy Wall-Clock)" --> P1["Fan out M workers in isolated worktrees; stagger by 1 TTFT (Thm 11); verify via test oracle (Axiom 10)"]
    Q1 -- "No (Optimize E[C]/p)" --> Q2{"Read-only high-noise search? (D_raw >= 10k, rho <= 0.20)"}
    Q2 -- "No (Tight sequential edits)" --> INLINE["STAY INLINE in Parent Context; apply nonhuman action-space rules (avoid -39% to -70% coord penalty)"]
    Q2 -- "Yes" --> Q3{"Lean Cheap Scout available (mu <= 0.5, P_sub <= 6k) OR High r_c (>= 0.15)?"}
    Q3 -- "No (Heavy same-model cold)" --> Q4{"Warm prefix shared AND C_p > 80k?"}
    Q4 -- "No" --> INLINE
    Q4 -- "Yes" --> SCOUT["Spawn Isolated Subagent; enforce tau_sub < TTL_parent (Thm 12); return verbatim paths, lines, diffs"]
    Q3 -- "Yes" --> SCOUT
```

### 4. The Deterministic Compression Hierarchy & Empirical Ceiling of Shell Output Filters (RTK / SpillGuard)

Because weak-LLM scouting suffers from harness dependence, prefix tax (`P_sub > 0`), TTL risk (`τ > 0`), and unobservable competence (`ε > 0`), the universal **harness- and provider-agnostic** hierarchy for context compression is strictly ordered:

$$
\textbf{Deterministic Pre-Filter (}\mu = 0,\, P_{\text{sub}} = 0,\, \varepsilon = 0\textbf{)} \;\succ\; \textbf{Targeted Inline Read (Expert Model, }\texttt{nonhuman}\textbf{)} \;\succ\; \textbf{Subagent Delegation (Oracle-Verified / Wall-Clock Only)}
$$

However, **not all deterministic filters have meaningful bill headroom**. Classifying all `1,217` real Bash tool calls across `32` held-out DeepSeek 1214 SWE-Bench Pro trajectories (`16 baseline` + `16 nonhuman` `r13`) by command type — alongside Opus 5.5 native `Read/Grep/Bash` telemetry — exposes the true theoretical ceiling of shell output filters such as RTK (*Rust Token Killer*):

| Command Category (`r13`, `n = 16` `nonhuman` runs) | Share of Tool Bytes (`1,294k` chars) | Total Bill Share (`DS rc=0.02`) | Total Bill Share (`rc=0.05, wo=5`) | Total Bill Share (`GLM rc=0.186`) | Compressible by Shell Filter (RTK)? |
|---|---:|---:|---:|---:|---|
| **`code_read`** (`sed -n`/`cat`/`nl` source code) | **`67.1%`** | **`14.8%`** | **`19.4%`** | **`42.1%`** | **No** (mandatory code to edit) |
| **`search_list`** (`rg`/`grep`/`find`/`ls`) | `16.7%` | `3.8%` | `5.1%` | `11.1%` | Yes (partially) |
| **`test_run`** (`pytest`/`unittest`/`ansible-test`) | `6.2%` | `0.9%` | `1.0%` | `1.7%` | Yes (risk of cutting trace) |
| **`git_cmd`** (`git diff`/`status`/`log`) | `5.7%` | `0.8%` | `0.9%` | `1.4%` | Yes (partially) |
| **`edit_or_script` + `other`** | `4.3%` | `0.8%` | `0.9%` | `1.8%` | No |
| **Total RTK-Eligible (`test + search + git`)** | `28.6%` | `5.6%` | `6.9%` | `14.3%` | — |
| **Max Idealized RTK Saving (`70%` lossless, `0` retries)** | — | **`3.9%`** | **`4.8%`** | **`10.0%`** | *Upper bound only* |
| **Safe Lossless Spill-to-Disk Guard (`> 8KB`, `80%`)** | — | **`0.4%`** | **`0.5%`** | **`1.0%`** | *Zero stacktrace loss* |

*(Cross-check on Claude Opus 5.5 native tools: **all** `tool_result` tokens combined — `Read` + `Grep` + `Bash` — equal only **`8.2%`** of total bill under `nonhuman` [`8.6%` baseline], capping Bash-only RTK savings on Opus at **`< 2%–3%`**.)*

**Two engineering conclusions follow directly from combining this table with Theorem 15b (`ε / p < ΔC / C_p`):**
1. **Do NOT bundle or clone RTK inside `nonhuman`:** A `3.9%–4.8%` theoretical ceiling (`< 3%` on Opus) leaves almost zero margin for RTK's documented failure modes (over-aggressive stacktrace truncation forcing retry loops `+ΔN`, SQLite recall failures inside read-only OS/Docker sandboxes, and native `Read`/`Grep` bypass). Even a `4%` silent failure rate (`1` extra failed task per `25`) makes lossy shell filtering net negative in `E[C]/p`.
2. **Where the real `15%–42%` untapped tool-result mass lives — and why `nonhuman v1.2` already approaches the floor:** Inspecting all `214` `code_read` calls in `r13 nonhuman` reveals **`93.5%` (`200/214`) are already targeted line ranges (`median 86` lines)** — `nonhuman v1.2` already cut `code_read` bytes by `-28.0%` (`1,445kB → 1,040kB`) and read calls by `-33.7%` (`323 → 214`), leaving only `14` whole-file reads across 16 repositories. Adding extra language-specific AST/outline round-trips risks adding `+1` call without meaningful byte headroom.

### 5. Empirical Test of Proactive Mid-Run Clean Restart / Compaction — The Re-Derivation Tax (`r15`)

To test whether mid-run context resets can cut quadratic growth or rescue failing runs, we executed a controlled zero-leakage **Clean Restart ablation (`r15`)** on the 5 heaviest/failing `>15`-turn tasks of DeepSeek 1214 (`h01, h04, h05, h08, h12` — `66.0%` of total 16-task `r13 nonhuman` spend; full report: [`results/ablation_clean_restart/RESULT.md`](../results/ablation_clean_restart/RESULT.md)):

- **Protocol:** Phase 1 runs `nonhuman v1.2` (`--max-turns 15`); upon hitting turn 15, a 1-shot zero-tool handoff call distills `<350` words of factual state + live `/app` `git diff`, and Phase 2 resumes in a fresh context (`ctx0 ≈ 5.8k`, `--max-turns 60`) in the same container. All 3 phases are billed honestly (`5/5` fresh `gold` controls passed).
- **Result (`REJECT` proactive mid-run restart):** Cache reads fell **`-20.2%`** (`15.33M → 12.24M`), yet total cost jumped **`+26.9%` (`1.269×`, `2,179.0k → 2,764.6k`)**, losing on **`4/5` tasks** (`h05` blew up `2.596×`; only the `53`-call marathon `h04` saved `-12.8%`) and rescuing **`0/2` failures** (`3/5 → 3/5` resolved).
- **The Re-Derivation Tax:** Idealized compaction math (Theorem 5) assumes `ΔN = 0, Δin = 0, Δh = 0` post-reset. In reality, wiping context triggered **`+63.6%` fresh re-reads (`+160.7k` at `1×`)**, **`+47.5%` calls (`183 → 270`)**, and **`+30.1%` output/thinking (`+486.8k` units at `4×`)** — a **`+647.5k` Re-Derivation Tax** that crushed **`+61.8k`** of cache-read savings by **`10.5×`** (and still loses **`+20.2%`–`+21.1%`** when re-priced at Opus/Gemini/Astra `r_c = 0.05, w_o = 5`, barely breaking even at `-0.7%` even on GLM-5.4 `r_c = 0.186`).
- **Operational Law:** Never proactively reset or compact mid-run for token savings; reserve compaction/restart strictly for hard context limits or `2×` long-context pricing cliffs (`>200k–272k` tokens).

---

## Part IV — The Unified 4-Layer Optimization Stack

Every coding agent stack optimizes along **four orthogonal, multiplicative layers**:

| Layer | Owner | Equation Terms Controlled | Universal Engineering Laws |
|---|---|---|---|
| **Layer 1: Model & Effort Routing** | Router / User | `w_o`, `r_c`, `μ`, `p`, thinking regime `h_k` | Match model tier to task entropy (Hydrogen matched Neon `16/16` at `3.3×` lower `$` and `4.6×` faster wall time). Never leave flagship `max` reasoning effort uncapped on routine tasks (Axiom 8). Use two-stage cascades when `q < (c_2 − c_1 − c_v)/c_2'` (Theorem 8). |
| **Layer 2: Harness & KV-Cache Physics** | Harness (`Claude Code`, `Codex`, `Antigravity`) | `P`, `u`, `w_c`, `r_c`, TTL expiry, `q_k` eviction, tool truncation | Keep static prefix strictly immutable & ordered (static first, volatile last). Strip unused tool/MCP schemas from `P` (`48.5k` vs `10.4k` is a `4.7×` prefix penalty). Truncate raw tool stdout *at the harness boundary* before entry (Axiom 5). Keep orchestrator KV-cache alive during long subagent waits (Theorem 12). |
| **Layer 3: Subagent & Context Topology** | Orchestrator / Swarm | `ρ`, `R`, `P_sub`, `μ`, `M`, error amplification `A_e` | Use asymmetric **Lean Cheap Read-Only Scouts** (`μ ≤ 0.25, P_sub ≤ 5k`) for noisy exploration; keep tightly coupled sequential editing inline. Stagger parallel fan-outs by 1 TTFT (Theorem 11). Require verbatim verifiable artifacts (paths, symbols, test logs), never lossy prose summaries. Ground merges in deterministic test/compiler oracles (Axiom 10). |
| **Layer 4: Behavioral Skill (`nonhuman`)** | System Prompt / `SKILL.md` | `N`, batching factor, `δ_i`, `o_k`, indirect `h_k` suppression, contract safety `p` | Encode **short, direct action-space imperatives** (~700 tokens): batch independent calls, locate before reading, edit each file once, quiet tool flags, verify once, never cut security/contract guards. **Never** inject optimization equations or meta-thinking instructions into the prompt (Axiom 7). |

---

## Part V — Remaining Theoretical Gaps & Experimental Roadmap

### 1. Open Mathematical ↔ Empirical Frontier
1. **Batching Work-Conservation Law:** Separate `δ_i = δ_req,i + δ_bloat,i` so Theorem 2 formally predicts when batching raises per-step `g` while lowering total cost `C` (observed on Opus, Neon, Hydrogen).
2. **Long-Context Pricing Cliffs:** Extend Theorem 1 with retroactive `2×` step-multipliers above `200k–272k` context (Neon touched `314k`), yielding hard boundaries where compaction or subagent isolation jumps from optional to mandatory.
3. **Stateful vs. Stateless Retries (Theorem 7):** Generalize i.i.d. stateless retries to **in-session error-feedback retries** where attempt `2` inherits context `C_1 + δ_err` with conditional resolve rate `p_2 > p_1`, deriving the exact cutoff between *continue debugging in-session* vs. *fresh restart* (attacking the `1.62×` failure tax).
4. **Empirical Calibration of Unmeasured Theorems (Thms 5, 6, 8–13):** Compaction EOQ, mid-session model switching, two-stage cascades, and live subagent handoff quality `p'/p` await direct controlled SWE-Bench Pro measurement (`0` compactions and `0` subagent spawns occurred in the single-agent baseline corpus).

### 2. High-Leverage Next Frontiers (Beyond Freezing `SKILL.md v1.2`)

Four independent negative ablations/ceilings (`v1.3-rc` math-in-prompt `+15.6%`, cold same-model subagents `0%–22%` wins, shell output filter ceiling `<4.8%`, and Clean Restart `+26.9%` Re-Derivation Tax) plus `93.5%` ranged `code_read` saturation confirm that **`nonhuman v1.2` as a pure Layer-4 behavioral skill is near its Pareto optimum and should be frozen**. Genuine remaining headroom lies **outside** tweaking prompt prose:

| Priority | Frontier / Experiment | Scientific Question Tested | Projected Spend |
|---|---|---|---|
| **P1** | **Layer 1 + Layer 4 Oracle-Gated Escalation Cascade (Theorem 8)** — DeepSeek 1214 + `nonhuman` (`$0.062`/task) escalating only failing runs to Hydrogen/Opus + `nonhuman` | Can a deterministic-oracle cascade push 16-task SWE-Bench Pro to `16/16` at `~$0.18/resolved` (`3.5×–11×` cheaper than single flagship)? Measure real false-acceptance leak `1 − π` (`Theorem 8b`). | `~$0–$2` *(mostly computable from existing logs + local-test audit)* |
| **P2** | **Multi-Session "Next Agent" Compounding Benchmark** (Agent A writes code in `nonhuman` vs verbose baseline → fresh Agent B maintains/extends Agent A's code) | Directly tests `nonhuman`'s founding philosophy (*"optimise for the next agent"*): does `nonhuman`-authored code reduce downstream maintenance tokens without harming accuracy? | `~$2–$4` |
| **P3** | **High-`r_c` Regime Validation — GLM-5.4 (`r_c = 0.186`)** (2-task smoke probe `~$2.5`, then 16 tasks) | First frontier test where cache-read weight is `3.7×–9.3×` higher (`64%` of bill), testing quadratic savings amplification and Theorem 10's crossover. | `$2.5` probe / `~$32–$40` full |
| **P4** | **Multi-Seed Variance Audit (`n = 3`)** on DeepSeek 1214 | Quantify run-to-run variance on `h01`–`h16` to address the `n = 1` limitation for publication rigor. | `~$2–$3` |

---

## References

- **Local Machine-Checked Proofs & Empirical Corpus:**
  - [`proofs/AgenticCostMath.lean`](../proofs/AgenticCostMath.lean) · [`proofs/SubagentCostMath.lean`](../proofs/SubagentCostMath.lean) · [`proofs/verify_lean.py`](../proofs/verify_lean.py) — 29 Lean 4.29.1 theorems (`Rat`, zero `sorry`)
  - [`scripts/audit_science.py`](../scripts/audit_science.py) — reproducible quantitative audit & counterfactual subagent replay
  - [`README.md`](../README.md) · [`FAILURE_MODES.md`](../FAILURE_MODES.md) · [`results/MODEL.md`](../results/MODEL.md)
  - Held-out SWE-Bench Pro reports: [Opus 5.5](../results/real/README.md) · [Gemini 4 Neon](../results/real_gemini_neon/RESULT.md) · [Gemini 4 Hydrogen](../results/real_gemini_hydrogen/RESULT.md) · [DeepSeek 1214](../results/real_deepseek_1214/RESULT.md) · [GPT-6.3 Astra](../results/real_gpt_astra/RESULT.md) · [`v1.3-rc` Math-in-Prompt Ablation](../results/ablation_v13_math/RESULT.md) · [`r15` Clean-Restart Ablation](../results/ablation_clean_restart/RESULT.md)
- **External Literature:**
  - Snell et al. (2024), *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters*
  - Zhou et al., *When More Thinking Hurts: Overthinking in LLM Test-Time Compute Scaling*
  - Anthropic (2025), *How We Built Our Multi-Agent Research System* (`4×` single-agent / `15×` multi-agent token scaling; `+90.2%` breadth-first orchestrator-worker gain)
  - Kim et al. (Google Research / DeepMind / MIT), *Towards a Science of Scaling Agent Systems* / *Capable language models can outgrow the benefits of collaboration* (*Nature Machine Intelligence* — `17.2×` vs `4.4×` error amplification; `~45%` capability saturation; `-39%` to `-70%` sequential degradation)
  - Chroma Research, *Context Rot: Measuring Effective Context Length in LLMs*
  - Manus Engineering, *Context Engineering for AI Agents* (KV-cache prefix stability, offloading, isolation)
