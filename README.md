<div align="center">

<img alt="nonhuman — Agent-first coding mode" src="assets/banner-dark-v2.jpg" width="100%">

<br>

**Agent-first coding mode. One 700-token skill for any coding agent. 513/516 hidden security tests retained.**

[![Claude Opus 5.5](https://img.shields.io/badge/Claude_Opus_5.5-−18%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real/README.md)
[![Gemini 4 Neon XHigh](https://img.shields.io/badge/Gemini_4_Neon_XHigh-−23%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gemini_neon/RESULT.md)
[![Gemini 4 Hydrogen XHigh](https://img.shields.io/badge/Gemini_4_Hydrogen_XHigh-−29%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gemini_hydrogen/RESULT.md)
[![DeepSeek V4.1 Flash-1214](https://img.shields.io/badge/DeepSeek_Flash--1214-−30%25_cost_(13%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_deepseek_1214/RESULT.md)
[![GPT-6.3 Astra High](https://img.shields.io/badge/GPT--6.3_Astra_High-−42%25_cost_(15%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gpt_astra/RESULT.md)

[Install](#install) · [Philosophy](#philosophy) · [Rules](#rules) · [Math](#math) · [Science](docs/SCIENCE.md) · [Benchmarks](#benchmarks) · [Contribute](#3-community-benchmarks-prs-welcome) · [Limits](#limits) · [Brand](docs/BRAND.md)

</div>

---

<p align="center">
  <a href="results/real/README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-opus-dark.svg"><img alt="Claude Opus 5.5: -18% billed cost (16/16 resolved, 13.7 to 11.2 calls)" src="assets/card-opus-light.svg" width="48.8%"></picture></a>&nbsp;
  <a href="results/real_gemini_neon/RESULT.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-neon-dark.svg"><img alt="Gemini 4 Neon XHigh: -23% billed cost (16/16 resolved, 28.2 to 20.6 calls)" src="assets/card-neon-light.svg" width="48.8%"></picture></a>
  <br>
  <a href="results/real_gemini_hydrogen/RESULT.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-hydrogen-dark.svg"><img alt="Gemini 4 Hydrogen XHigh: -29% billed cost (16/16 resolved, 24.6 to 17.1 calls)" src="assets/card-hydrogen-light.svg" width="48.8%"></picture></a>&nbsp;
  <a href="results/real_deepseek_1214/RESULT.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-deepseek-dark.svg"><img alt="DeepSeek V4.1 Flash-1214: -30% billed cost (13/16 vs 12/16 resolved, 32.6 to 24.7 calls)" src="assets/card-deepseek-light.svg" width="48.8%"></picture></a>
  <br>
  <a href="results/real_gpt_astra/RESULT.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-astra-dark.svg"><img alt="GPT-6.3 Astra High: -42% billed cost (15/16 vs 14/16 resolved, 20.6 to 16.5 calls)" src="assets/card-astra-light.svg" width="48.8%"></picture></a>&nbsp;
  <a href="https://github.com/nagisanzenin/nonhuman/issues/new?template=request_benchmark.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-request-dark.svg"><img alt="Request a model to benchmark — open a GitHub Issue" src="assets/card-request-light.svg" width="48.8%"></picture></a>
</p>

## Install

```bash
# Claude Code (verified live)
claude plugin marketplace add nagisanzenin/nonhuman
claude plugin install nonhuman@nonhuman

# Antigravity (verified live)
agy plugin install https://github.com/nagisanzenin/nonhuman
```

<details>
<summary><strong>All supported agents &amp; IDEs</strong> (Codex, Gemini CLI, Cursor, Windsurf, Cline, Copilot, Kiro, AGENTS.md)</summary>

<br>

| Platform | Command |
|---|---|
| **Claude Code** *(verified live)* | `claude plugin marketplace add nagisanzenin/nonhuman` → `claude plugin install nonhuman@nonhuman` |
| **Antigravity** *(verified live)* | `agy plugin install https://github.com/nagisanzenin/nonhuman` |
| **Codex** *(verified live)* | `codex plugin marketplace add nagisanzenin/nonhuman` → `codex plugin add nonhuman@nonhuman` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/nonhuman` |
| **Cursor · Windsurf · Cline · Copilot · Kiro** | copy the platform file from [`rules/`](rules/) |
| **AGENTS.md agents** *(OpenCode, Amp, Goose, Jules)* | append [`rules/AGENTS.md`](rules/AGENTS.md) |

</details>

---

## Philosophy

Agent-written code is increasingly read only by agents. Comments, padding, narration, and extra round-trips serve a human reader who is not there, and every following agent pays for them. Optimise for the next agent: **fewest billed tokens per correct, secure result.** Readability is optional. Validation, auth, escaping, bounds checks, and error handling are not.

## Rules

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/rules-dark.svg">
  <img alt="Five operational rules of nonhuman v1.2 (~700 tokens): 01 Fewer calls, 02 Cut output never contract, 03 Keep what agents need, 04 Small tool output, 05 Never cut security guards" src="assets/rules-light.svg">
</picture>

> Full text: [`skills/nonhuman/SKILL.md`](skills/nonhuman/SKILL.md) · Failure modes & guards: [`FAILURE_MODES.md`](FAILURE_MODES.md)

---

## Math

An agent run is $N \ge 1$ model calls. Call 1 sends the fixed prefix $P$ ($u$ cold cache-write share, $1 - u$ warm cache-read share). After each call $i \in \{1, \dots, N - 1\}$, the loop appends $\delta_i$ tokens (tool results, prior reply, and prior thinking when kept), written to cache on call $i + 1$ and read on calls $i + 2, \dots, N$ (the final call's output is never cached). In units of one fresh input token (cache write $w_c$, cache read $r_c$, output $w_o$):

$$
C = \underbrace{P\left(w_c u + r_c(N - u)\right)}_{\text{prefix re-reads}} + \underbrace{\sum_{i=1}^{N-1} \delta_i\left(w_c + r_c(N - 1 - i)\right)}_{\text{context growth}} + \underbrace{w_o \sum_{k=1}^{N} (o_k + h_k)}_{\text{output + thinking}}
$$

$$
\mathbb{E}[C_{\text{task}}] = \frac{\mathbb{E}[C]}{p_{\text{success}}}
$$

> **Lean 4 proofs:** All 29 cost, quadratic-crossover, thinking break-even, cache-invalidation, compaction-EOQ, model-switching, retry, cascade, subagent-delegation, stochastic cache-eviction, and competence/silent-error theorems are machine-checked over exact rationals (`Rat`) in Lean 4.29.1 with zero `sorry` and zero external imports: [`proofs/AgenticCostMath.lean`](proofs/AgenticCostMath.lean) (20) & [`proofs/SubagentCostMath.lean`](proofs/SubagentCostMath.lean) (9) (`python3 proofs/verify_lean.py`).
>
> **Body of Science & Subagent Economics:** Full synthesis of the 10 future-proof invariant axioms (stress-tested at 100× intelligence), cross-model empirical laws across all 352+ runs, and counterfactual subagent replay (`python3 scripts/audit_science.py`): [`docs/SCIENCE.md`](docs/SCIENCE.md).
>
> **Why the formula is not inside `SKILL.md`:** A controlled ablation (`v1.3-rc`) embedding the exact Lean 4 objective into the prompt increased DeepSeek V4.1 Flash-1214 cost by `+15.6%` (`1.156×`, 95% CI `1.05–1.30`), driven `69%` by `+21.9%` thinking-token inflation (`12/16` vs `13/16` resolved) — confirming Theorem 3 (`marginal_thinking_breakeven`) empirically: [`results/ablation_v13_math/RESULT.md`](results/ablation_v13_math/RESULT.md).

**Claude Opus 5.5** (`1 / 1.25 cw / 0.05 cr / 5 out`), **Gemini 4 Neon** (`$3 / $0.15 / $15` per 1M), **Gemini 4 Hydrogen** (`$1.50 / $0.075 / $7.50` per 1M), **DeepSeek V4.1 Flash-1214** (`$0.30 / $0.006 / $1.20` peak), and **GPT-6.3 Astra High** (`$8 / $0.40 / $40` Standard `<=272k` ctx, checked `2026-12-17`) all follow this exact accounting (`0.00%` match across all 240 SWE-Bench Pro runs):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/math-summary-dark.svg">
  <img alt="Empirical cost mechanics across 240 held-out SWE-Bench Pro runs: visible output is only 11% to 26% of the bill across all five models, and corr(calls, cost) ranges from 0.62 to 0.91" src="assets/math-summary-light.svg">
</picture>

**$N$ is the lever.** Cutting round-trips and tool-output bloat shrinks context growth across every model and eliminates whole thinking turns on reasoning models.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cost-anatomy-dark.svg">
  <img alt="Per-run cost decomposition (prefix, context growth, visible output, thinking) for No skill, Ponytail, and nonhuman on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High" src="assets/cost-anatomy-light.svg">
</picture>

---

## Benchmarks

### 1. Real repositories — SWE-Bench Pro *(primary)*

16 held-out Python tasks from the [SWE-Bench Pro](https://arxiv.org/abs/2509.16941) public `hard` split (`h01`–`h16`: 6 `ansible`, 6 `openlibrary`, 4 `qutebrowser`), `n = 1` per arm, no-network Docker containers with hidden tests removed, graded by the official evaluator ([documented fixes](bench/real/EVALUATOR_PATCH.md)) with `16/16` passing gold-patch controls on all five models.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/benchmarks-summary-dark.svg">
  <img alt="5-model SWE-Bench Pro hard leaderboard comparing No skill, Ponytail, and nonhuman v1.2 across Claude Opus 5.5 (-18%, 16/16), Gemini 4 Neon XHigh (-23%, 16/16), Gemini 4 Hydrogen XHigh (-29%, 16/16), DeepSeek V4.1 Flash-1214 (-30%, 13/16 vs 12/16), and GPT-6.3 Astra High (-42%, 15/16 vs 14/16)" src="assets/benchmarks-summary-light.svg">
</picture>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/cost-per-task-dark.svg">
  <img alt="Billed cost per held-out SWE-Bench Pro task (h01-h16) relative to no skill on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High" src="assets/cost-per-task-light.svg">
</picture>

<details>
<summary><strong>Per-model reports, protocol disclosures &amp; <code>verify.py</code> reproduction commands</strong> (Opus 5.5 · Neon · Hydrogen · DeepSeek 1214 · Astra 6.3)</summary>

<br>

- **Claude Opus 5.5** *(Claude Code · pre-registered)* — [`results/real/README.md`](results/real/README.md) · [`PREREG.md`](results/real/PREREG.md)
  - Pre-registered criteria (`cost ≤ 0.95×`, `L − W ≤ 2`), task list, and skill hash locked before the first v1.2 run; all passed (`0.82×`, `16/16`, `15/16` cheaper, `0.85×` vs Ponytail).
  - Verify: `python3 scripts/verify.py`
- **Gemini 4 Neon XHigh** *(Antigravity CLI · cross-model & cross-harness)* — [`results/real_gemini_neon/RESULT.md`](results/real_gemini_neon/RESULT.md)
  - `0.77×` (`$32.32` vs `$42.20`), `16.2m → 13.8m` wall time, `0.87×` vs Ponytail (`14/16` cheaper) despite Antigravity loading both `rules/AGENTS.md` and `rules/GEMINI.md` (`+1,467` tok vs `+715` tok). By repo: `ansible` `0.73×`, `openlibrary` `0.82×`, `qutebrowser` `0.73×`. `refs == 0`.
  - Verify: `python3 scripts/verify.py --runs results/real_gemini_neon/billed_runs.csv --grades results/real_gemini_neon/grades_neon.jsonl`
- **Gemini 4 Hydrogen XHigh** *(Antigravity CLI · cross-tier)* — [`results/real_gemini_hydrogen/RESULT.md`](results/real_gemini_hydrogen/RESULT.md)
  - `0.71×` (`$9.81` vs `$13.87`), `3.8m → 3.0m` wall time, `41.3k → 33.2k` thinking, `0.84×` vs Ponytail (`15/16` cheaper). Identical `16/16` resolve rate as Neon at `4.6×` faster wall time and `3.3×` lower spend. By repo: `ansible` `0.71×`, `openlibrary` `0.69×`, `qutebrowser` `0.76×`. Subtracting a brief `+4.4k` hub prefix shift on 5 runs during `h09`–`h11` yields `0.709×` (`0.715×` on the `n = 13` exact-`ctx0` tasks).
  - Verify: `python3 scripts/verify.py --runs results/real_gemini_hydrogen/billed_runs.csv --grades results/real_gemini_hydrogen/grades_hydrogen.jsonl --cache-write 1.0 --cache-read 0.05 --output-weight 5.0`
- **DeepSeek V4.1 Flash-1214** *(Claude Code · generalisation)* — [`results/real_deepseek_1214/RESULT.md`](results/real_deepseek_1214/RESULT.md) *(Nov 25 archive: [`results/real_deepseek/RESULT.md`](results/real_deepseek/RESULT.md))*
  - `0.70×` (`$0.99` vs `$1.42` peak), `7.8m → 4.8m` wall time, `37.4k → 25.6k` thinking, `13/16` vs `12/16` base (`W1 / L0`, sole arm resolving `h01`) and `11/16` Ponytail (`0.93×` vs Ponytail). Clean `--append-system-prompt-file` injection (`+619` tok `nonhuman` / `+703` tok Ponytail verified via `ctx0` on `16/16`; earlier file-read attempt discarded after host-read refusals). By repo: `ansible` `0.75×`, `openlibrary` `0.67×`, `qutebrowser` `0.58×`.
  - Verify: `python3 scripts/verify.py --runs results/real_deepseek_1214/billed_runs.csv --grades results/real_deepseek_1214/grades_ds_1214.jsonl --cache-write 1.0 --cache-read 0.02 --output-weight 4.0`
- **GPT-6.3 Astra High** *(Codex CLI `0.178.0-alpha.5` · cross-harness)* — [`results/real_gpt_astra/RESULT.md`](results/real_gpt_astra/RESULT.md) · [`audit.json`](results/real_gpt_astra/audit.json)
  - `0.58×` (`$9.10` vs `$15.69` Standard `<=272k` prices checked `2026-12-17`; `$0` actual spend via ChatGPT Plus), `2.1k → 1.4k` thinking, `15/16` vs `14/16` (`W1 / L0`, sole arm resolving `h01`; all three missed `h02`), `0.60×` vs Ponytail (`14/16` cheaper; `nonhuman` cut context growth `−56%` vs Ponytail `−3%`). By repo: `ansible` `0.65×`, `openlibrary` `0.47×`, `qutebrowser` `0.71×`.
  - Disclosures (`audit.json`): exact local `AGENTS.md` deltas (`+644` / `+716` tok on `16/16`), wall time across separate quota waves is not a controlled latency check, `5` discarded attempts (disk guard/quota), `1` deduplicated token snapshot (`h14 nonhuman`), two `h07` vendor submodules retained refs (no vendor history queries observed), and reference-harness stripping of public test edits overlapping hidden `test_patch` paths.
  - Verify: `python3 scripts/verify.py --runs results/real_gpt_astra/billed_runs.csv --grades results/real_gpt_astra/grades_astra.jsonl --cache-write 1.25 --cache-read 0.05 --output-weight 5`

</details>

---

### 2. Controlled fixtures *(secondary)*

Four services (`py`, `ts`, `rs`, `c`, 23 tasks total) with hidden functional and **security** tests (SQLi, path traversal, authz, overflow, XSS, ASan leaks); specs never mention security. `n = 3` runs per language per arm.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fixtures-summary-dark.svg">
  <img alt="Controlled security fixtures summary: both Claude Opus 5.5 and Gemini 4 Neon XHigh retain 513/516 hidden security tests (exact tie with no skill) while cutting cost to 0.86x (0.78x cache-normalised) on Opus and 0.77x (12/12 cheaper) on Neon" src="assets/fixtures-summary-light.svg">
</picture>

> [!NOTE]
> **Fixture disclaimers:** Controlled fixtures are synthetic multi-task single-prompt tests meant to stress-test security retention, not a substitute for real repositories. Opus 5.5 fixture ratios use the pre-2026-11-25 10% cache-read weight and all Opus v1.2 runs started with a cold prompt cache (`≈+20k` units/run, a harness artifact). Gemini 4 Neon XHigh fixtures use official `$3 / $0.15 / $15` list prices (`12/12` runs cheaper: `py 0.84×`, `ts 0.80×`, `rs 0.74×`, `c 0.70×`) and ran `no skill` vs `nonhuman v1.2` only (Ponytail was evaluated on the primary 16-task SWE-Bench Pro benchmark instead). Raw data: [`results/fixture_v12/`](results/fixture_v12/) · [`results/fixture_gemini_neon/`](results/fixture_gemini_neon/README.md).

---

### 3. Community benchmarks *(PRs welcome)*

We are an indie dev team — so far we have funded full held-out runs on **Claude Opus 5.5** *(Claude Code)*, **Gemini 4 Neon XHigh** *(Antigravity CLI)*, **Gemini 4 Hydrogen XHigh** *(Antigravity CLI)*, **DeepSeek V4.1 Flash-1214** *(Claude Code)*, and **GPT-6.3 Astra High** *(Codex CLI)*. Want to test `nonhuman` on **Claude Sonnet, Qwen, DeepSeek V4 Pro, Cursor, Windsurf, Cline, or OpenCode**? **Negative and mixed results are just as welcome as wins.**

- **Leaderboard & unclaimed combos:** [`results/community/README.md`](results/community/README.md)
- **How to submit a PR (Track A SWE-Bench Pro or Track B ~$5–$15 Fixtures):** [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Claim a Model × Harness before spending API credits:** [Open a Claim Issue](https://github.com/nagisanzenin/nonhuman/issues/new?template=claim_benchmark.yml)
- **Automated CI verification:** Every PR is checked by `python3 scripts/validate_submission.py --all --markdown` (recomputes cost from raw tokens, checks gold controls, and generates a 95% bootstrap CI table).

---

## Limits

- Real-repo tasks are Python only (`ansible`, `openlibrary`, `qutebrowser`): Go and JS repos hung or OOM'd under x86 emulation on the test host.
- `n = 1` per arm per SWE-Bench Pro task: `16/16` parity across Opus 5.5, Gemini 4 Neon XHigh, and Gemini 4 Hydrogen XHigh, plus `+1` resolve deltas on DeepSeek V4.1 Flash-1214 (`13/16` vs `12/16`) and GPT-6.3 Astra High (`15/16` vs `14/16`), rule out large regressions, not small single-digit resolve differences.
- Thinking budgets were left at each harness's default (or `high` on Astra / DeepSeek); results cover frontier and fast-tier reasoning models (Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High), and may vary on smaller non-reasoning models.

---

<div align="center">

<sub>MIT License · Brand guidelines &amp; assets in <a href="docs/BRAND.md">docs/BRAND.md</a> · Reproduce all numbers via <code>python3 scripts/verify.py</code></sub>

</div>
