<div align="center">

<img alt="nonhuman — Agent-first coding mode" src="assets/banner-dark-v2.jpg" width="100%">

<br>

**Agent-first coding mode. One 700-token skill for any coding agent. 513/516 hidden security tests retained.**

[![Claude Opus 5.5](https://img.shields.io/badge/Claude_Opus_5.5-−18%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real/README.md)
[![Gemini 4 Neon XHigh](https://img.shields.io/badge/Gemini_4_Neon_XHigh-−23%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gemini_neon/RESULT.md)
[![Gemini 4 Hydrogen XHigh](https://img.shields.io/badge/Gemini_4_Hydrogen_XHigh-−29%25_cost_(16%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gemini_hydrogen/RESULT.md)
[![DeepSeek V4.1 Flash-1214](https://img.shields.io/badge/DeepSeek_Flash--1214-−30%25_cost_(13%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_deepseek_1214/RESULT.md)
[![GPT-6.3 Astra High](https://img.shields.io/badge/GPT--6.3_Astra_High-−42%25_cost_(15%2F16)-C8FF2E?style=flat-square&labelColor=111114)](results/real_gpt_astra/RESULT.md)

[Install](#install) · [Philosophy](#philosophy) · [Rules](#rules) · [Math](#math) · [Benchmarks](#benchmarks) · [Contribute](#3-community-benchmarks-prs-welcome) · [Limits](#limits) · [Brand](docs/BRAND.md)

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

| # | Principle | Operational Rule |
|---|---|---|
| **01** | **Fewer calls** | Batch independent tool calls; read targeted ranges once; one edit per file; verify once; check every requirement against the diff before replying. |
| **02** | **Cut ephemeral output, never the contract** | No narration, recap, or re-printed code; minimal diffs; reuse before writing. Keep exact spec names and every required case — smallest diff never means smallest behaviour. |
| **03** | **Keep what the next agent needs** | Typed signatures (codebase convention); a one-line comment only for a non-obvious invariant or security reason; at most one compact test. |
| **04** | **Small tool output** | `-q`, `| tail`, grep for failures; never cut off the failing line. |
| **05** | **Never cut security guards** | Keep validation, auth, escaping, path-traversal guards, bounds/overflow checks, and data-loss error handling intact. |

> Full text: [`skills/nonhuman/SKILL.md`](skills/nonhuman/SKILL.md) · Failure modes & guards: [`FAILURE_MODES.md`](FAILURE_MODES.md)

---

## Math

An agent run is $N$ model calls. Call 1 pays for the fixed prefix $P$ ($u$ cache-write misses); each subsequent call re-reads $P$ plus every accumulated delta $\Delta_i$ (tool results, edits, prior turns) and emits visible output $o_i$ and thinking $h_i$. In units of one fresh input token (cache write $w_c$, cache read $r_c$, output $w_o$):

$$
C = \underbrace{P\left(w_c u + r_c(N - u)\right)}_{\text{prefix re-reads}} + \underbrace{\sum_{i=1}^{N} \Delta_i\left(w_c + r_c(N - i)\right)}_{\text{context growth}} + \underbrace{w_o \sum_{i=1}^{N} (o_i + h_i)}_{\text{output + thinking}}
$$

$$
\mathbb{E}[C_{\text{task}}] = \frac{C}{p_{\text{success}}}
$$

**Claude Opus 5.5** (`1 / 1.25 cw / 0.05 cr / 5 out`), **Gemini 4 Neon** (`$3 / $0.15 / $15` per 1M: `1 / 0.05 cr / 5 out`, $w_c = 1$), **Gemini 4 Hydrogen** (`$1.50 / $0.075 / $7.50` per 1M: `1 / 0.05 cr / 5 out`, $w_c = 1$), **DeepSeek V4.1 Flash-1214** (`$0.30 / $0.006 / $1.20` peak: `1 / 0.02 cr / 4 out`, $w_c = 1$), and **GPT-6.3 Astra High** (`$8 / $0.40 / $40` per 1M Standard `<=272k` ctx, checked `2026-12-17`: `1 / 0.05 cr / 5 out`, `cw = 0` from CLI) all follow this exact accounting (matching every run bill to `0.00%` across all 240 SWE-Bench Pro runs):

| Quantity (48 held-out runs per model) | Claude Opus 5.5 | Gemini 4 Neon XHigh | Gemini 4 Hydrogen XHigh | DeepSeek V4.1 Flash-1214 | GPT-6.3 Astra High |
|---|---|---|---|---|---|
| one extra call · $\text{corr}(N, C)$ | `≈ 13.4k` (`6.7%`) · `0.63` | `≈ 30.7k` (`4.0%`) · `0.62` | `≈ 21.4k` (`4.4%`) · `0.66` | `≈ 11.8k` (`4.9%`) · `0.91` | `≈ 5.5k` (`5.3%`) · `0.76` |
| no-skill bill split (prefix · growth · visible · thinking) | `32%` · `30%` · `25%` · `13%` | `5%` · `38%` · `11%` · `47%` | `7%` · `45%` · `12%` · `36%` | `3%` · `26%` · `21%` · `50%` | `12%` · `54%` · `26%` · `8%` |
| ceiling of "write terser code" alone | visible output is `25%` of bill | visible output is `11%` of bill | visible output is `12%` of bill | visible output is `21%` of bill | visible output is `26%` of bill |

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
  <source media="(prefers-color-scheme: dark)" srcset="assets/cost-per-task-dark.svg">
  <img alt="Billed cost per held-out SWE-Bench Pro task (h01-h16) relative to no skill on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High" src="assets/cost-per-task-light.svg">
</picture>

#### Claude Opus 5.5 *(Claude Code · pre-registered)*

| Metric (`h01`–`h16`, `n = 1` / arm) | No skill | Ponytail | **nonhuman v1.2** |
|---|---:|---:|---:|
| Billed cost at list prices (95% CI) | `1.00×` | `0.96×` (`0.89–1.05`) | **`0.82×` (`0.76–0.88`)** |
| Model calls / run | `13.7` | `14.8` | **`11.2`** (`−18%`) |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `16/16` | `16/16` | **`16/16`** (`W0 / L0`) |
| Tasks cheaper than no skill | — | `10/16` | **`15/16`** |

- **Pre-registration:** criteria (`cost ≤ 0.95×`, `L − W ≤ 2`), task list, and skill hash were [locked before the first v1.2 run](results/real/PREREG.md); all passed.
- **Data & verification:** [`results/real/`](results/real/README.md) · `python3 scripts/verify.py` (standard library only).

#### Gemini 4 Neon XHigh *(Antigravity CLI · cross-model & cross-harness check)*

| Metric (`h01`–`h16`, `n = 1` / arm) | No skill | Ponytail | **nonhuman v1.2** |
|---|---:|---:|---:|
| Billed cost at `$3 / $0.15 / $15` list prices (95% CI) | `1.00×` (`$42.20`) | `0.88×` (`0.83–0.92`, `$36.96`) | **`0.77×` (`0.72–0.81`, `$32.32`)** |
| Model calls / run | `28.2` | `24.8` | **`20.6`** (`−27%`) |
| Wall time / run | `16.2m` | `14.6m` | **`13.8m`** (`−15%`) |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `16/16` | `16/16` | **`16/16`** (`W0 / L0`) |
| Tasks cheaper than no skill | — | `14/16` | **`16/16`** |

- **Vs Ponytail:** **`0.87×` (`0.83–0.92`)**, cheaper on **14/16** tasks — even though Antigravity loaded both `rules/AGENTS.md` and `rules/GEMINI.md` (`+1,467` tok prefix vs Ponytail's `+715` tok).
- **By repository:** `ansible` `0.73×`, `openlibrary` `0.82×`, `qutebrowser` `0.73×`. All post-base git refs were purged before every run (`refs == 0`).
- **Data & verification:** [`results/real_gemini_neon/RESULT.md`](results/real_gemini_neon/RESULT.md) · `python3 scripts/verify.py --runs results/real_gemini_neon/billed_runs.csv --grades results/real_gemini_neon/grades_neon.jsonl`.

#### Gemini 4 Hydrogen XHigh *(Antigravity CLI · cross-tier generalisation)*

| Metric (`h01`–`h16`, `n = 1` / arm) | No skill | Ponytail | **nonhuman v1.2** |
|---|---:|---:|---:|
| Billed cost at `$1.50 / $0.075 / $7.50` list prices (95% CI) | `1.00×` (`$13.87`) | `0.84×` (`0.77–0.91`, `$11.64`) | **`0.71×` (`0.65–0.77`, `$9.81`)** |
| Model calls / run | `24.6` | `23.6` | **`17.1`** (`−30%`) |
| Wall time / run | `3.8m` | `3.3m` | **`3.0m`** (`−20%`) |
| Thinking tokens / run | `41.3k` | `33.9k` | **`33.2k`** (`−20%`) |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `16/16` | `16/16` | **`16/16`** (`W0 / L0`) |
| Tasks cheaper than no skill | — | `14/16` | **`16/16`** |

- **Vs Ponytail:** **`0.84×` (`0.79–0.90`)**, cheaper on **15/16** tasks (only `h14` was lower on Ponytail), while carrying the same Antigravity dual-file rule prefix (`+1,468` tok median vs Ponytail's `+717` tok).
- **Vs Gemini 4 Neon XHigh:** Identical **`16/16`** resolve rate across all three arms at **`4.6×` faster** wall time (`3.0m` vs `13.8m`) and **`3.3×` lower** implied spend (`$9.81` vs `$32.32` across 16 `nonhuman` tasks).
- **By repository & `ctx0` audit:** `ansible` `0.71×`, `openlibrary` `0.69×`, `qutebrowser` `0.76×` (`16/16` cheaper, `0` errors/retries, `refs == 0`). Subtracting a brief `+4.4k` hub system-prefix shift on 5 runs during `h09`–`h11` leaves the ratio virtually unchanged at `0.709×` (`0.715×` on the `n = 13` exact-`ctx0` tasks).
- **Data & verification:** [`results/real_gemini_hydrogen/RESULT.md`](results/real_gemini_hydrogen/RESULT.md) · `python3 scripts/verify.py --runs results/real_gemini_hydrogen/billed_runs.csv --grades results/real_gemini_hydrogen/grades_hydrogen.jsonl --cache-write 1.0 --cache-read 0.05 --output-weight 5.0`.

#### DeepSeek V4.1 Flash-1214 *(Claude Code · generalisation check)*

| Metric (`h01`–`h16`, `n = 1` / arm) | No skill | Ponytail | **nonhuman v1.2** |
|---|---:|---:|---:|
| Billed cost at DeepSeek list prices (`1 / 0.02 / 4`, 95% CI) | `1.00×` (`$1.42` peak) | `0.75×` (`0.61–0.85`, `$1.06`) | **`0.70×` (`0.57–0.81`, `$0.99`)** |
| Model calls / run | `32.6` | `27.2` | **`24.7`** (`−24%`) |
| Wall time / run | `7.8m` | `5.3m` | **`4.8m`** (`−38%`) |
| Thinking tokens / run | `37.4k` | `25.4k` | **`25.6k`** (`−32%`) |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `12/16` | `11/16` (`W0 / L1`) | **`13/16`** (`W1 / L0`) |
| Tasks cheaper than no skill | — | `13/16` | **`14/16`** |

- **Vs Ponytail:** **`0.93×` (`0.83–1.07`)**, cheaper on **10/16** tasks, and **`+2` more tasks resolved** (`13/16` vs `11/16`; `nonhuman` was the only arm to resolve `h01`, while Ponytail lost `h14`).
- **Clean system-prompt injection:** All 3 arms received byte-identical `PROMPT.md` and `--allowedTools`; skills were loaded via `--append-system-prompt-file` (`+619` tok `nonhuman` / `+703` tok Ponytail verified via Turn-1 `ctx0` on `16/16` tasks). An earlier `1214` attempt using the legacy file-read prompt was discarded because `1214` refused host file reads on `20/32` rule runs (`14/32` never saw the skill); cross-checking `nonhuman` against that discarded run's clean baseline still yields `0.81×` (`0.75×` vs the 2-run pooled baseline).
- **By repository:** `ansible` `0.75×`, `openlibrary` `0.67×`, `qutebrowser` `0.58×` (`4/4` cheaper). All post-base git refs were purged before every run (`refs == 0`).
- **Data & verification:** [`results/real_deepseek_1214/RESULT.md`](results/real_deepseek_1214/RESULT.md) *(Nov 25 Flash archive: [`results/real_deepseek/RESULT.md`](results/real_deepseek/RESULT.md))* · `python3 scripts/verify.py --runs results/real_deepseek_1214/billed_runs.csv --grades results/real_deepseek_1214/grades_ds_1214.jsonl --cache-write 1.0 --cache-read 0.02 --output-weight 4.0`.

#### GPT-6.3 Astra High *(Codex CLI · cross-harness generalisation)*

| Metric (`h01`–`h16`, `n = 1` / arm) | No skill | Ponytail | **nonhuman v1.2** |
|---|---:|---:|---:|
| Billed cost at `$8 / $0.40 / $40` Standard prices (95% CI) | `1.00×` (`$15.69`) | `0.97×` (`0.89–1.07`, `$15.21`) | **`0.58×` (`0.49–0.68`, `$9.10`)** |
| Model calls / run | `20.6` | `19.2` | **`16.5`** (`−20%`) |
| Thinking tokens / run | `2.1k` | `2.2k` | **`1.4k`** (`−32%`) |
| Resolved (`FAIL_TO_PASS` + `PASS_TO_PASS`) | `14/16` | `14/16` (`W0 / L0`) | **`15/16`** (`W1 / L0`) |
| Tasks cheaper than no skill | — | `10/16` | **`15/16`** |

- **Vs Ponytail:** **`0.60×` (`0.52–0.70`)**, cheaper on **14/16** tasks, and **`+1` more task resolved** (`15/16` vs `14/16`; `nonhuman` was the only arm to resolve `h01`, while all three missed `h02`). Ponytail barely reduced Astra's dominant context-growth term (`−3%`), whereas `nonhuman` cut context growth by **`−56%`**.
- **By repository:** `ansible` `0.65×` (`6/6` cheaper, `5/6` vs `4/6` resolved), `openlibrary` `0.47×` (`6/6` cheaper), `qutebrowser` `0.71×` (`3/4` cheaper).
- **Protocol & disclosures:** Codex CLI `0.178.0-alpha.5`, byte-identical `PROMPT.md`, isolated local `AGENTS.md` (`+644` tok `nonhuman` / `+716` tok Ponytail exact on `16/16` tasks), OpenAI Standard short-context (`<=272k`) prices checked `2026-12-17` (`$0` actual spend via ChatGPT Plus; wall time across separate quota waves is not a controlled latency check). Disclosed in [`audit.json`](results/real_gpt_astra/audit.json): `5` discarded attempts (disk guard/quota), `1` deduplicated token snapshot (`h14 nonhuman`), two `h07` vendor submodules with retained refs (no vendor history queries observed), and reference-harness stripping of public test edits overlapping hidden `test_patch` paths.
- **Data & verification:** [`results/real_gpt_astra/RESULT.md`](results/real_gpt_astra/RESULT.md) · `python3 scripts/verify.py --runs results/real_gpt_astra/billed_runs.csv --grades results/real_gpt_astra/grades_astra.jsonl --cache-write 1.25 --cache-read 0.05 --output-weight 5`.

---

### 2. Controlled fixtures *(secondary)*

Four services (`py`, `ts`, `rs`, `c`, 23 tasks total) with hidden functional and **security** tests (SQLi, path traversal, authz, overflow, XSS, ASan leaks); specs never mention security. `n = 3` runs per language per arm.

| Model (harness) | Arm | Billed cost | Calls / run | Security tests | Functional tests |
|---|---|---:|---:|---:|---:|
| **Claude Opus 5.5** *(Claude Code)* | No skill | `1.00×` | — | `513/516` | `499/510` |
| | Ponytail | `1.00×` | — | `513/516` | `498/510` |
| | nonhuman v1.0 | `0.71×` | — | `513/516` | `498/510` |
| | **nonhuman v1.2** | `0.86×` (`≈0.78×` cache-norm.) | — | **`513/516`** | **`498/510`** |
| **Gemini 4 Neon XHigh** *(Antigravity CLI)* | No skill | `1.00×` (`$14.62`) | `8.9` | `513/516` | `501/510` |
| | **nonhuman v1.2** | **`0.77×` (`0.73–0.81`, `$11.20`)** | **`6.1`** | **`513/516`** | **`501/510`** |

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
