# Failure modes

nonhuman only removes things. Each rule can therefore break a result only in a few known ways, and the skill carries one guard for each. New rules must be added here first; a change to the skill needs a row in this table, not a benchmark win.

| rule | how it could break a correct result | guard in SKILL.md |
|---|---|---|
| Fewer calls: batch, read once | missing context from skipped exploration | independent calls are merged into one turn, not dropped; "Locate first (grep or the failing test), then read only the needed line ranges" |
| Fewer calls: verify once | stopping before every requirement is met | requirement check against the diff before the final reply (no extra call) |
| Fewer calls: stop when done | an uncovered caller, variant or file | the same requirement check; "cover every case each requirement names" |
| Less output: smallest diff | doing less than the spec ("smallest behaviour") | "smallest diff never means smallest behaviour" |
| Less output: terse code | renamed identifiers drifting from the spec or codebase | "keep the exact names the spec, interface and codebase use" |
| Less output: no comments | a lost non-obvious invariant | one-line comment allowed for invariants and security reasons |
| Less output: types optional | missing types costing the next agent lookups | keep typed signatures; follow the codebase |
| Less output: ≤ 1 test | an untested new behaviour | one compact test for new non-trivial logic |
| Small tool output | a truncated failure line | never cut off the failing line |
| Formal math objective in prompt (`v1.3-rc` ablation) | analytical priming inflates thinking `h_k` past Theorem 3 break-even (`+21.9%` thinking, `+15.6%` total cost, `12/16` vs `13/16` resolved on DeepSeek 1214) | **rejected (`v1.2` kept)**: derive rules from math offline, keep prompt as lean operational imperatives ([`results/ablation_v13_math/RESULT.md`](results/ablation_v13_math/RESULT.md)) |
| Proactive mid-run Clean Restart / compaction (`r15` ablation) | Re-Derivation Tax (`+63.6%` fresh re-reads, `+30.1%` output/thinking, `+47.5%` calls) overwhelms `-20.2%` cache-read savings by `5×–10.5×` (`+26.9%` net cost, `4/5` worse, `0/2` failures rescued) | **rejected**: keep continuous prefix-cached sessions; compact/restart only at hard context limits or `2×` long-context pricing cliffs ([`results/ablation_clean_restart/RESULT.md`](results/ablation_clean_restart/RESULT.md)) |
| (all) | dropped validation, auth, escaping or bounds | "Never cut" list; if unsure, keep the guard |

Observed so far (real-repo pilot): one renamed-identifier miss and one incomplete-cleanup miss, both in the "terseness leaking into the contract" rows. The v1.2 guards were written for those rows, not for those tasks.
