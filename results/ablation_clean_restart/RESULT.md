# Negative Ablation: Proactive Mid-Run Clean Restart / Context Reset (`r15` vs `r13`)

**Decision: REJECT proactive mid-run Clean Restart / compaction — keep continuous prefix-cached sessions (`nonhuman v1.2`) unchanged.**

Interrupting long runs at turn `15` and restarting in a fresh context (`ctx0 ≈ 5.8k`) with a structured `<350`-word factual handoff plus live `/app` workspace diff **did** reduce cache-read tokens by `-20.2%` (`15.33M → 12.24M`), yet caused a **`+26.9%` net cost regression** (`1.269×`, `2,179.0k → 2,764.6k` units) across the 5 heaviest/failing tasks of DeepSeek V4.1 Flash-1214 (`h01, h04, h05, h08, h12` — representing `66.0%` of the entire 16-task `r13 nonhuman` spend). Clean Restart lost on **`4/5` tasks**, rescued **`0/2` failures** (`3/5 → 3/5` resolved), and increased `E[C]/p` by **`+26.9%`**.

The mechanism is the **Re-Derivation Tax**: resetting context trades cheap cached reads (`0.02×`–`0.05×`) for expensive fresh re-reads (`+63.6%`, `1×`) and massive re-thinking/output generation (`+30.1%`, `4×`–`5×`). Re-derivation overhead (`+647.5k` units) overwhelmed cache-read savings (`+61.8k` units) by **`10.5×`** on DeepSeek — and still loses **`+20.2%` to `+21.1%`** when re-priced under Opus/Gemini/Astra rates (`r_c = 0.05, w_o = 5`).

---

## 1. Hypothesis & Zero-Leakage Protocol (`r15`)

- **Hypothesis:** In `r13 nonhuman`, the 5 heaviest/failing `>15`-turn tasks (`h01` `41c`, `h04` `53c`, `h12` `45c FAIL`, `h08` `23c`, `h05` `21c FAIL`) consumed `66.0%` of total 16-task spend and reached `57k–165k` context. Resetting context cleanly at turn `15` (preserving edits on disk in `/app` and passing a compact factual handoff) might curb quadratic context re-reading and break failure loops on `h05` and `h12`.
- **Protocol (100% harness- & language-agnostic, zero hidden-test leakage):**
  - Identical headless Claude Code `--bare` harness, byte-identical `PROMPT.md` and `nonhuman v1.2` system prompt (`sha256: 0d1915ea919dde5cf92df882587953901794563ccbd7aa6f19e4137e127a0471`), `--network none` Docker containers, purged git refs (`refs == 0`), and official SWE-Bench Pro evaluator (`5/5` fresh `gold_r0` controls passed).
  - **Phase 1 (`out_p1.jsonl`):** Run `nonhuman v1.2` with `--max-turns 15`. If `subtype == "success"`, stop immediately.
  - **Handoff (`out_handoff.jsonl`):** If Phase 1 hits `error_max_turns`, capture live workspace state (`git status -s`, `git diff --stat`, head 120 lines of `git diff`) plus recent Phase-1 commands/notes/tool tails, and run ONE zero-tool (`--tools "" --max-turns 1`) stateless distillation call producing a `<350`-word factual handoff (verbatim file paths, line ranges, root cause, edits on disk, ruled-out dead ends, next command).
  - **Phase 2 (`out_p2.jsonl`):** Launch a brand-new `claude --bare` session (`ctx0 ≈ 5.8k`, `--max-turns 60`) in the **same** Docker container `/app` with original `PROMPT.md` + the factual handoff + live git snapshot.
  - **Honest accounting:** Total `r15` tokens and billed units sum **all three phases** (`P1 + Handoff + P2`).

---

## 2. Headline & Per-Task Results (`h01, h04, h05, h08, h12`, DeepSeek 1214)

| Task | Repo | `r13` Continuous (`calls · cost · res`) | `r15` Clean Restart (`P1+HO+P2 · cost · res`) | `r15` Handoff Cost | `r15 / r13` | `r13 → r15` Wall Time |
|---|---|---:|---:|---:|---:|---:|
| `h01` | ansible | **41c · 672.9k · PASS** (`48/48`) | 16+1+35 = 52c · 800.6k · PASS (`48/48`) | `42.7k` (`10.2k` out) | `1.190×` | `782s → 597s` |
| `h04` | ansible | 53c · 605.9k · PASS (`5/5`) | **16+1+40 = 57c · 528.3k · PASS** (`5/5`) | `25.6k` (`5.8k` out) | **`0.872×`** | `756s → 396s` |
| `h05` | ansible | **21c · 158.0k · FAIL** (`8/17`) | 16+1+45 = 62c · 410.2k · FAIL (`8/17`) | `6.0k` (`1.0k` out) | `2.596×` | `131s → 354s` |
| `h08` | openlibrary | **23c · 290.7k · PASS** (`11/11`) | 16+1+18 = 35c · 314.9k · PASS (`11/11`) | `9.6k` (`1.6k` out) | `1.083×` | `529s → 244s` |
| `h12` | openlibrary | **45c · 451.4k · FAIL** (`10/11`) | 16+1+47 = 64c · 710.7k · FAIL (`9/11`) | `42.9k` (`10.1k` out) | `1.574×` | `605s → 598s` |
| **Total (5 tasks)** | — | **183c · 2,179.0k · 3/5** (`$0.654` Peak) | **270c · 2,764.6k · 3/5** (`$0.829` Peak) | **`126.8k`** (`21.7%` of delta) | **`1.269×` (`+26.9%`)** | `2,803s → 2,189s` |

- **Aggregate token shifts (`r13 → r15`):**
  - Cache reads (`cr`): `15.33M → 12.24M` (**`-20.2%`** — context shrinkage worked as intended)
  - Fresh uncached input (`in + cw`): `252.6k → 413.3k` (**`+63.6%`** — Phase 2 had to re-read files lost in summary)
  - Calls: `183 → 270` (**`+47.5%`**)
  - Output + thinking (`o + h`): `404.9k → 526.6k` (**`+30.1%`** — **`+486.8k` units = `83.1%` of the `+585.6k` total cost regression**)
- **Effective cost per resolved task (`E[C]/p`):** `726.3k → 921.5k` (`$0.218 → $0.276` Peak per resolved task, **`+26.9%`**).

---

## 3. Mechanism: The Re-Derivation Tax Across All Pricing Regimes

Re-pricing the exact aggregate `r13` vs `r15` token volumes under every frontier pricing table shows why mid-run compaction / Clean Restart loses money across standard providers:

| Pricing Regime (`in / cw / cr / out`) | `r13` Continuous | `r15` Clean Restart | Ratio (`r15 / r13`) | Cache-Read Saving | Re-Read + Re-Think Penalty | Penalty / Saving |
|---|---:|---:|---:|---:|---:|---:|
| **DeepSeek 1214** (`1 / 1 / 0.02 / 4`) | `2,178.8k` | `2,764.5k` | **`1.269×` (`+26.9%`)** | `+61.8k` | **`+647.5k`** | **`10.5×`** |
| **Gemini / Astra** (`1 / 1 / 0.05 / 5`) | `3,043.7k` | `3,658.4k` | **`1.202×` (`+20.2%`)** | `+154.5k` | **`+769.2k`** | **`5.0×`** |
| **Claude Opus** (`1 / 1.25 / 0.05 / 5`) | `3,106.8k` | `3,761.7k` | **`1.211×` (`+21.1%`)** | `+154.5k` | **`+809.4k`** | **`5.2×`** |
| **GLM-5.4** (`1 / 1 / 0.186 / 3.143`) | `4,377.0k` | `4,345.5k` | `0.993×` (`-0.7%`) | `+574.7k` | `+543.2k` | `0.95×` *(barely flat)* |

1. **Why idealized compaction math (Theorem 5) overestimates savings:** Theorem 5 (`compaction_oneshot_saving` in [`proofs/AgenticCostMath.lean`](../../proofs/AgenticCostMath.lean)) assumes `ΔN = 0`, `Δin = 0`, and `Δh = 0` after compacting. On real reasoning models, resetting context erases the model's exact code memory and latent reasoning state, forcing a **Re-Derivation Tax** (`+160.7k` fresh re-reads + `+121.7k` extra output/thinking tokens) that dwarfs cheap cache-read savings by **`5×–10.5×`**.
2. **Handoff calls are not free on reasoning models:** Even a single zero-tool summary call burned `1.0k–10.2k` thinking+output tokens (`126.8k` units across 5 tasks).
3. **Premature reset amplifies near-completion tasks (`h05`):** Interrupting `h05` at turn `15` (when `r13` terminated at turn `21`) broke momentum and triggered a `45`-turn Phase-2 spiral (`2.596×` cost, identical `8/17` f2p). Only `h04` (a `53`-call, `165k`-context marathon) saw a modest `-12.8%` saving (`0.872×`).

---

## 4. Audit & Reproduction

- **Audit:** `5/5` tasks completed with `rc == 0`, `5/5` fresh `gold_r0` controls PASS, `0` leftover Docker containers/images. Actual prepaid DeepSeek API balance drop: **`$0.390`** (`$9.75 → $9.36`, Off-Peak pricing).
- **Files in this directory:** [`billed_runs.csv`](billed_runs.csv), [`grades_r15.jsonl`](grades_r15.jsonl).
- **Reproduce aggregate & cross-pricing comparison (standard library only):**
  ```bash
  python3 -c '
  import csv
  r15 = list(csv.DictReader(open("results/ablation_clean_restart/billed_runs.csv")))
  r13_all = {r["task"]: r for r in csv.DictReader(open("results/real_deepseek_1214/billed_runs.csv")) if r["arm"]=="nonhuman"}
  r13 = [r13_all[r["task"]] for r in r15]
  s = lambda rows, k: sum(float(r[k]) for r in rows)
  c13, c15 = s(r13, "cost"), s(r15, "cost")
  cr13, cr15 = s(r13, "cr"), s(r15, "cr")
  o13, o15 = s(r13, "out"), s(r15, "out")
  worse = sum(float(a["cost"]) > float(b["cost"]) for a, b in zip(r15, r13))
  print(f"r15 / r13 = {c15/c13:.3f}x ({(c15/c13-1)*100:+.1f}%), worse={worse}/5")
  print(f"cr: {cr13/1e6:.2f}M -> {cr15/1e6:.2f}M ({(cr15/cr13-1)*100:+.1f}%) | out: {o13/1e3:.1f}k -> {o15/1e3:.1f}k ({(o15/o13-1)*100:+.1f}%)")
  '
  ```
- **Operational Takeaway:** Never proactively reset or compact an active coding session mid-run to chase cache-read savings. Keep continuous prefix-cached sessions with entry-level discipline (`nonhuman v1.2`), and trigger compaction/restart **only** at hard context ceilings or `2×` long-context pricing cliffs (`>200k–272k` tokens).
