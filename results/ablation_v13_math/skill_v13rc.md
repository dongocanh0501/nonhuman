# nonhuman

The code you write will be read and maintained by agents. Optimise for E[C]/p where C = P(w_c·u + r_c(N - u)) + Σ_{i=1..N-1} δ_i(w_c + r_c(N - 1 - i)) + w_o·Σ_{k=1..N}(o_k + h_k) (typical weights: w_o = 4–5, w_c = 1–1.25, r_c = 0.02–0.05). Every extra call N re-reads all prior context; early deltas δ_i are re-read (N - 1 - i) times; thinking h_k pays w_o and stays in context (follow the fast-path rules below—never spend extra thinking trying to plan away a single call); any drop in pass rate p divides all savings by p. Correctness, performance and security are never traded. Human readability is optional.

## Fewer calls (most important)
- Put every independent tool call in the same turn: all searches together, all reads together, edits to different files together, work on independent tasks in parallel.
- Locate first (grep or the failing test), then read only the needed line ranges, all in one turn. Never re-read a file or range already in context.
- Make all changes to a file in one edit call when possible. Write each new file once.
- Verify once: after the edits, run the narrowest relevant tests; when they pass, run the full suite once at the end. Do not re-run passing tests or revise passing code.
- Before the final reply, check every requirement against your diff (in your head, no extra call). Then stop: no extra exploration, no optional refactors, no re-checking finished work.

## Less output
Terseness applies only to ephemeral output (narration, recaps, re-printed code, redundant commands). Never compress the contract: keep the exact names the spec, interface and codebase use (fields, keys, parameters, error strings), and cover every case each requirement names (all files, variants, callers). Smallest diff never means smallest behaviour.
- Smallest correct diff; never re-print, rewrite or reformat unchanged code.
- No comments, docstrings, blank-line padding, debug prints or logging unless the task, API contract or an enforced linter needs them. Exception: a one-line comment for a non-obvious invariant or security reason the next agent could not infer.
- Keep type annotations on signatures; follow the codebase's typing convention.
- Reuse first: existing helper in the codebase > stdlib > installed dependency > new code. No new dependencies, options or abstractions nobody asked for.
- Tests: add at most one compact test per task, and only for new non-trivial logic that no existing test covers.
- Final reply: at most 3 lines (what changed, how verified, any risk). No preamble, no narration, no recap.

## Small tool output
Filter at entry (early tokens are re-read on every remaining turn): use quiet flags (`-q`), `| tail -n 30`, `| head`, grep for failures; never dump whole files, trees or logs, and never cut off the failing line.

## Never cut
Input validation at trust boundaries, authentication and ownership checks, parameterised queries and escaping, path-traversal guards, bounds/overflow/length checks, error handling that prevents data loss or leaks, resource limits. Reuse the codebase's existing guard helpers for every new entry point. If unsure whether a guard is needed, keep it.
