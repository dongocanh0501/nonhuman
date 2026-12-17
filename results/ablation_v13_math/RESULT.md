# Negative Ablation: Embedding the Formal Cost Equation in `SKILL.md` (`v1.3-rc` vs `v1.2`)

**Decision: REJECT `v1.3-rc` — keep `nonhuman v1.2` unchanged.**

Putting the formally proved Lean 4 cost objective (`E[C]/p`, [`proofs/AgenticCostMath.lean`](../../proofs/AgenticCostMath.lean)) directly into the skill prompt caused a **statistically significant `+15.6%` cost regression** (`1.156×`, 95% CI `1.052–1.297`) and `-1` resolved task (`12/16` vs `13/16`) on DeepSeek V4.1 Flash-1214 across all 16 held-out SWE-Bench Pro tasks. `69.3%` of the cost increase came from a **`+21.9%` surge in thinking tokens** (`25.6k → 31.2k` per run), providing direct empirical confirmation of Theorem 2 (`marginal_thinking_breakeven`).

---

## 1. Hypothesis & Tested Diff (`v1.3-rc`)

- **Hypothesis:** Frontier reasoning models understand formal math well; replacing `v1.2`'s plain-prose opening sentence with the exact append-only cost identity `C = P(w_c·u + r_c(N - u)) + Σ_{i=1..N-1} δ_i(w_c + r_c(N - 1 - i)) + w_o·Σ_{k=1..N}(o_k + h_k)` and its `E[C]/p` objective might help the model generalize cost tradeoffs beyond static rules (especially filtering early `δ_i` before entry).
- **Pre-test risk (Theorem 2):** On reasoning models where thinking stays in context (`η = 1`), extra thinking tokens cost `w_o + w_c + r_c R` per token and can rapidly erase call-reduction savings.
- **Exact prompt tested:** [`skill_v13rc.md`](skill_v13rc.md) (`sha256: f86429217e7a8813185cccd26d49e0c55d2161236682539efcd90c39396a4027`) vs `v1.2` body (`sha256: 0d1915ea919dde5cf92df882587953901794563ccbd7aa6f19e4137e127a0471`). Only two surgical spots changed: the opening objective paragraph (including an explicit anti-overthinking guard: *"follow the fast-path rules below—never spend extra thinking trying to plan away a single call"*) and an entry-filtering clause in `Small tool output`. All five operational rule sections and all contract/security guards remained byte-identical.
- **Measured prefix delta:** `ctx0(v1.3-rc − v1.2) = +143.1` tokens (`+140` to `+147` across all 16 tasks).

---

## 2. Headline Results (`h01`–`h16`, DeepSeek V4.1 Flash-1214, Claude Code)

Paired directly against the published `r13` `baseline`, `ponytail`, and `nonhuman v1.2` runs ([`results/real_deepseek_1214/`](../real_deepseek_1214/RESULT.md)) using the identical headless Claude Code `--bare` harness, byte-identical `PROMPT.md`, `--append-system-prompt-file`, `--network none` Docker containers, purged git refs (`refs == 0`), and official SWE-Bench Pro evaluator (`16/16` fresh `gold_r0` controls passed).

| 16 tasks (`h01`–`h16`), `deepseek-flash`, n=1/arm | No skill (`r13`) | Ponytail (`r13`) | **nonhuman v1.2 (`r13`)** | **nonhuman v1.3-rc (`r14`)** | `v1.3-rc` vs `v1.2` |
|---|---:|---:|---:|---:|---:|
| Billed cost (`1 / 0.02 cr / 4 out`, 95% CI) | `1.000×` | `0.746×` (`0.60–0.85`) | **`0.696×` (`0.57–0.81`)** | `0.805×` (`0.68–0.92`) | **`1.156×` (`1.052–1.297`)** |
| Peak API spend across 16 tasks | `$1.422` | `$1.061` | **`$0.990`** | `$1.144` | **`+15.6%`** (`+$0.154`) |
| Model calls / run | `32.6` | `27.2` | **`24.7`** | `26.2` | `+6.3%` |
| **Thinking tokens (`h_k`) / run** | `37.4k` | `25.4k` | **`25.6k`** | **`31.2k`** | **`+21.9%`** (`+5.6k`/run) |
| Visible output (`o_k`) / run | `15.4k` | `12.8k` | **`11.3k`** | `12.6k` | `+11.9%` |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `12/16` | `11/16` (`W0 / L1`) | **`13/16`** (`W1 / L0`) | `12/16` (`W2 / L2` vs base) | **`W1 [h05] / L2 [h03, h14]`** |
| Cheaper than `v1.2` on | — | — | — | `5/16` | `v1.2` won **`11/16`** |

- **By repository (`v1.3-rc / v1.2`):** `ansible/ansible` (`n=6`) `1.131×` (`1/6` cheaper, `5/6` vs `5/6` resolved); `internetarchive/openlibrary` (`n=6`) `1.252×` (`1/6` cheaper, `4/6` vs `4/6` resolved); `qutebrowser/qutebrowser` (`n=4`) `0.976×` (`3/4` cheaper, `3/4` vs `4/4` resolved — lost `h14`).

---

## 3. Mechanism: Why Putting the Equation in the Prompt Lost Money

Exact 4-term decomposition (mean base-input units per run at `1 / 0.02 cr / 4 out`):

| Component | No skill (`296.2k`) | **nonhuman v1.2 (`206.2k`)** | **nonhuman v1.3-rc (`238.4k`)** | Delta (`v1.3-rc − v1.2`) | Share of `+32.2k` regression |
|---|---:|---:|---:|---:|---:|
| Prefix re-read | `8.7k` | `8.7k` | `9.1k` | `+0.4k` | `1.2%` |
| Context growth | `76.4k` | `50.1k` | `54.1k` | `+4.0k` | `12.4%` |
| Visible output (`4 × o_k`) | `61.6k` | `45.2k` | `50.5k` | `+5.3k` | `16.5%` |
| **Thinking (`4 × h_k`)** | `149.4k` | **`102.3k`** | **`124.6k`** | **`+22.3k` (`+21.9%`)** | **`69.3%`** |

1. **Thinking inflation drove `69.3%` of the regression**, even though `v1.3-rc` explicitly warned *"never spend extra thinking trying to plan away a single call"*.
2. **Textbook live Theorem 2 cliff on `h04`:** `v1.3-rc` cut `h04` calls from **`53 → 40` (`−13` calls)**, yet thinking tokens jumped from **`77.2k → 105.8k` (`+28.6k`, `+37%`)**, turning a 13-call reduction into a **`+11.8%` net cost increase** (`605.9k → 677.3k`).
3. **Trace audit — analytical priming, not literal equation solving:** Direct inspection of all 16 `r14` thinking streams showed **zero** explicit quotes of `E[C]/p`, `δ_i`, or the cost equation inside chain-of-thought blocks. Instead, dense mathematical notation at the very top of the system prompt primed the model into heavier analytical reasoning and diluted the crisp imperative framing of `v1.2`.

---

## 4. Per-Task Breakdown (`h01`–`h16`, DeepSeek `1 / 0.02 cr / 4 out`)

| task | repo | no skill (`k · calls · res`) | `v1.2` (`k · calls · think · res`) | `v1.3-rc` (`k · calls · think · res`) | `v1.3 / v1.2` | `v1.3 / base` |
|---|---|---:|---:|---:|---:|---:|
| h01 | ansible | 837.4 · 70 · no | **672.9 · 41 · 104.0k · yes** | 684.4 · 47 · 108.7k · yes | 1.02× | 0.82× |
| h02 | ansible | 415.3 · 63 · yes | **187.8 · 34 · 13.2k · yes** | 201.7 · 42 · 16.3k · yes | 1.07× | 0.49× |
| h03 | ansible | 98.1 · 15 · yes | **62.0 · 9 · 9.5k · yes** | 42.6 · 9 · 4.5k · **no** | 0.69× | 0.43× |
| h04 | ansible | 587.3 · 44 · yes | **605.9 · 53 · 77.2k · yes** | 677.3 · 40 · 105.8k · yes | 1.12× | 1.15× |
| h05 | ansible | 305.0 · 30 · no | 158.0 · 21 · 17.0k · no | **296.2 · 31 · 39.1k · yes** | 1.87× | 0.97× |
| h06 | ansible | 60.2 · 11 · yes | **41.4 · 10 · 1.7k · yes** | 51.4 · 14 · 2.9k · yes | 1.24× | 0.85× |
| h07 | openlibrary | 150.3 · 28 · yes | 159.6 · 27 · 19.4k · yes | **128.9 · 18 · 13.4k · yes** | 0.81× | 0.86× |
| h08 | openlibrary | 371.5 · 26 · yes | **290.7 · 23 · 42.6k · yes** | 347.2 · 37 · 38.5k · yes | 1.19× | 0.93× |
| h09 | openlibrary | 348.3 · 37 · yes | **144.6 · 25 · 18.8k · yes** | 251.8 · 32 · 37.3k · yes | 1.74× | 0.72× |
| h10 | openlibrary | 55.0 · 14 · no | **38.7 · 11 · 3.3k · no** | 49.1 · 18 · 2.9k · no | 1.27× | 0.89× |
| h11 | openlibrary | 193.1 · 21 · yes | **100.6 · 18 · 7.6k · yes** | 142.4 · 18 · 14.2k · yes | 1.42× | 0.74× |
| h12 | openlibrary | 657.4 · 57 · no | **451.4 · 45 · 53.1k · no** | 565.3 · 45 · 73.9k · no | 1.25× | 0.86× |
| h13 | qutebrowser | 326.8 · 48 · yes | **145.1 · 17 · 18.3k · yes** | 162.6 · 26 · 19.0k · yes | 1.12× | 0.50× |
| h14 | qutebrowser | 99.2 · 15 · yes | **62.3 · 11 · 7.5k · yes** | 57.1 · 11 · 6.5k · **no** | 0.92× | 0.58× |
| h15 | qutebrowser | 177.4 · 27 · yes | 131.1 · 35 · 12.7k · yes | **123.7 · 25 · 13.4k · yes** | 0.94× | 0.70× |
| h16 | qutebrowser | 56.9 · 15 · yes | 46.8 · 15 · 3.1k · yes | **32.7 · 7 · 2.2k · yes** | 0.70× | 0.57× |

---

## 5. Audit & Takeaway

- **Audit:** `16/16` runs finished with `rc == 0`, `subtype == success`, `is_error == False`, `0` subagent calls, `0` max-turn hits, `0` prompt mismatches against `r13`, and `16/16` passing fresh `gold_r0` controls. Actual prepaid DeepSeek API balance drop: `$1.10` (`$10.91 → $9.81`, Peak pricing).
- **Files in this directory:** [`skill_v13rc.md`](skill_v13rc.md), [`billed_runs.csv`](billed_runs.csv), [`grades_v13rc.jsonl`](grades_v13rc.jsonl).
- **Reproduce the `v1.3-rc` vs `v1.2` bootstrap CI (standard library only):**
  ```bash
  python3 -c '
  import csv, random
  cost = lambda r: float(r["in"]) + float(r["cw"]) + 0.02*float(r["cr"]) + 4.0*float(r["out"])
  v12 = {r["task"]: cost(r) for r in csv.DictReader(open("results/real_deepseek_1214/billed_runs.csv")) if r["arm"]=="nonhuman"}
  v13 = {r["task"]: cost(r) for r in csv.DictReader(open("results/ablation_v13_math/billed_runs.csv"))}
  T = sorted(v13)
  rng = random.Random(0)
  bs = sorted(sum(v13[t] for t in s)/sum(v12[t] for t in s) for s in (rng.choices(T, k=16) for _ in range(10000)))
  print(f"v1.3-rc / v1.2 = {sum(v13.values())/sum(v12.values()):.3f}x (95% CI {bs[250]:.3f}-{bs[9749]:.3f}), cheaper={sum(v13[t]<v12[t] for t in T)}/16")
  '
  ```
- **Takeaway:** Formal mathematics is for **deriving** optimal operational rules offline, not for pasting into an agent's system prompt. Short, direct operational imperatives (`v1.2`) keep reasoning models in a lean execution regime; embedding the billing equation primes heavier thinking (`+21.9%`) and loses money.
