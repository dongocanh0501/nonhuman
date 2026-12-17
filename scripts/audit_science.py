#!/usr/bin/env python3
"""Reproducible quantitative audit for docs/SCIENCE.md.

Mines all held-out SWE-Bench Pro (h01..h16) trajectories across the 5 benchmarked
models in results/, computes cross-model correlations, failure taxes, front-loading
shares, 4-channel savings attribution, context-rot exposure, and counterfactual
subagent break-even economics, and fuzz-verifies Theorems 9-14 over exact rationals.

Standard library only. Run from anywhere:
    python3 scripts/audit_science.py
"""
import csv
import json
import math
import pathlib
import random
import statistics
from fractions import Fraction

REPO = pathlib.Path(__file__).resolve().parent.parent
RES = REPO / "results"

MODELS = [
    ("Opus 5.5 (CC)",       RES / "real/billed_runs.csv",                 RES / "real/billed_calls.csv",                 RES / "real/grades_heldout.jsonl",              True,  1.25, 0.05, 5.0, 5.00),
    ("DS 1214 (CC)",        RES / "real_deepseek_1214/billed_runs.csv",   None,                                          RES / "real_deepseek_1214/grades_ds_1214.jsonl", False, 1.00, 0.02, 4.0, 0.30),
    ("Hydrogen XHigh (AG)", RES / "real_gemini_hydrogen/billed_runs.csv", RES / "real_gemini_hydrogen/billed_calls.csv", RES / "real_gemini_hydrogen/grades_hydrogen.jsonl", False, 1.00, 0.05, 5.0, 1.50),
    ("Neon XHigh (AG)",     RES / "real_gemini_neon/billed_runs.csv",     RES / "real_gemini_neon/billed_calls.csv",     RES / "real_gemini_neon/grades_neon.jsonl",     False, 1.00, 0.05, 5.0, 3.00),
    ("Astra High (Codex)",  RES / "real_gpt_astra/billed_runs.csv",       RES / "real_gpt_astra/billed_calls.csv",       RES / "real_gpt_astra/grades_astra.jsonl",      False, 1.00, 0.05, 5.0, 8.00),
]


def load_grades(path: pathlib.Path) -> dict:
    g = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d.get("arm") in ("baseline", "ponytail", "nonhuman"):
                g[(d["arm"], d["task"])] = bool(d["resolved"])
    return g


def load_runs(path: pathlib.Path, ho_only: bool) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        rs = [r for r in csv.DictReader(f) if r["arm"] in ("baseline", "ponytail", "nonhuman")]
    return [r for r in rs if r["task"].startswith("h")] if ho_only else rs


def pearson(xs: list[float], ys: list[float]) -> float:
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def verify_theorems_9_to_14() -> None:
    rng = random.Random(42)

    def rpos() -> Fraction:
        return Fraction(rng.randint(1, 50), rng.randint(1, 20))

    for _ in range(5000):
        Cp, Draw = rpos() * 1000, rpos() * 1000
        rho = Fraction(rng.randint(1, 9), 10)
        b = Fraction(rng.randint(0, 500), 1)
        k, m, R = rng.randint(1, 10), rng.randint(1, 10), rng.randint(1, 40)
        wc = Fraction(rng.randint(100, 125), 100)
        rc = Fraction(rng.randint(2, 25), 100)
        wo = Fraction(rng.randint(3, 6), 1)
        mu = Fraction(rng.randint(1, 10), 10)
        Psub, us = rpos() * 1000, Fraction(rng.randint(0, 1), 1)
        Cwork, Cwork_sub, y_orch = rpos() * 1000, rpos() * 1000, rpos() * 100
        ttl_flag = rng.randint(0, 1)

        cA = k * rc * Cp + Cwork + R * rc * Draw
        cB = (
            rc * Cp + wc * (b + rho * Draw) + wo * y_orch + R * rc * (b + rho * Draw)
            + mu * Psub * (wc * us + rc * (m - us)) + mu * Cwork_sub
            + ttl_flag * (wc - rc) * Cp
        )
        lhs = cA - cB
        rhs = (
            R * rc * ((1 - rho) * Draw - b)
            + (k - 1) * rc * Cp
            + (Cwork - mu * Cwork_sub)
            - mu * Psub * (wc * us + rc * (m - us))
            - (wc * (b + rho * Draw) + wo * y_orch)
            - ttl_flag * (wc - rc) * Cp
        )
        assert lhs == rhs
        net_tok = (1 - rho) * Draw - b
        if net_tok > 0:
            fgap = (
                mu * Psub * (wc * us + rc * (m - us))
                + wc * (b + rho * Draw) + wo * y_orch
                + ttl_flag * (wc - rc) * Cp
                - (k - 1) * rc * Cp
                - (Cwork - mu * Cwork_sub)
            )
            assert (lhs > 0) == (Fraction(R) > fgap / (rc * net_tok))
        M = rng.randint(1, 12)
        assert M * (wc * Psub) - (wc * Psub + (M - 1) * (rc * Psub)) == (M - 1) * (wc - rc) * Psub
        assert ((wc - rc) * Cp) / (rc * Cp) == (wc - rc) / rc
        p = Fraction(rng.randint(3, 10), 10)
        pp = Fraction(rng.randint(3, 10), 10)
        dC = (rpos() - rpos()) * 1000
        assert ((Cp - dC) / pp < Cp / p) == (dC / Cp > 1 - pp / p)
        # Theorem 14b: constant-hazard eviction surcharge
        g = rpos() * 100
        q = Fraction(rng.randint(1, 20), 100)
        evict_sum = sum((wc - rc) * q * (Psub + i * g) for i in range(m))
        assert evict_sum == (wc - rc) * q * (m * Psub + g * m * (m - 1) / 2)
        # Theorem 15a: competence fallback breakeven
        q_ok = Fraction(rng.randint(1, 10), 10)
        C_sub_v, C_in_v = rpos() * 100, rpos() * 100
        assert (C_sub_v + (1 - q_ok) * C_in_v < C_in_v) == (q_ok > C_sub_v / C_in_v)
        # Theorem 15b: silent-error ceiling
        eps = Fraction(rng.randint(1, 2), 10)
        if p > eps:
            assert ((Cp - dC) / (p - eps) < Cp / p) == (eps / p < dC / Cp)


def main() -> None:
    print("=== 1. FIVE-MODEL MASTER METRICS ON HELD-OUT SWE-BENCH PRO (h01..h16, 240 RUNS) ===")
    base_costs = {}
    for name, rpath, _, gpath, ho, wc, rc, wo, usd_m in MODELS:
        rs = load_runs(rpath, ho)
        g = load_grades(gpath)
        b = [r for r in rs if r["arm"] == "baseline"]
        n = [r for r in rs if r["arm"] == "nonhuman"]
        base_costs[name] = {r["task"]: float(r["cost"]) for r in b}
        pb = sum(g[(r["arm"], r["task"])] for r in b) / len(b)
        pn = sum(g[(r["arm"], r["task"])] for r in n) / len(n)
        cb = statistics.mean(float(r["cost"]) for r in b)
        cn = statistics.mean(float(r["cost"]) for r in n)
        ec_b = (cb / pb) * (usd_m / 1e6)
        ec_n = (cn / pn) * (usd_m / 1e6)
        print(
            f"  {name:20s}: base={cb/1e3:6.1f}k ({int(pb*16):2d}/16, ${ec_b:.3f}/res) -> "
            f"nh={cn/1e3:6.1f}k ({int(pn*16):2d}/16, ${ec_n:.3f}/res) | "
            f"cost={cn/cb:.3f}x | E[C]/p={(cn/pn)/(cb/pb):.3f}x"
        )

    print("\n=== 2. CROSS-MODEL LOG-COST CORRELATION (h01..h16, BASELINE) ===")
    mnames = list(base_costs)
    tasks = sorted(base_costs[mnames[0]])
    r_logs = []
    for i in range(len(mnames)):
        for j in range(i + 1, len(mnames)):
            rl = pearson(
                [math.log(base_costs[mnames[i]][t]) for t in tasks],
                [math.log(base_costs[mnames[j]][t]) for t in tasks],
            )
            r_logs.append(rl)
            print(f"  {mnames[i]:20s} vs {mnames[j]:20s}: r_log={rl:.3f}")
    print(f"  Range: r_log = {min(r_logs):.3f} .. {max(r_logs):.3f}")

    print("\n=== 3. FOUR-CHANNEL SAVINGS ATTRIBUTION (baseline -> nonhuman) ===")
    for name, rpath, _, _, ho, wc, rc, wo, _ in MODELS:
        rs = load_runs(rpath, ho)
        vals = {}
        for arm in ("baseline", "nonhuman"):
            ar = [r for r in rs if r["arm"] == arm]
            unc = statistics.mean(float(r["in"]) + wc * float(r["cw"]) for r in ar)
            cr = statistics.mean(rc * float(r["cr"]) for r in ar)
            th = statistics.mean(wo * float(r.get("think", 0) or 0) for r in ar)
            vis = statistics.mean(wo * (float(r["out"]) - float(r.get("think", 0) or 0)) for r in ar)
            tot = statistics.mean(float(r["cost"]) for r in ar)
            vals[arm] = (tot, unc, cr, vis, th)
        bt, bu, bc, bv, bth = vals["baseline"]
        nt, nu, nc, nv, nth = vals["nonhuman"]
        dt = bt - nt
        print(
            f"  {name:20s}: saved {dt/1e3:5.1f}k ({dt/bt*100:4.1f}%) = "
            f"unc {(bu-nu)/dt*100:5.1f}% + cr {(bc-nc)/dt*100:5.1f}% + "
            f"vis {(bv-nv)/dt*100:5.1f}% + think {(bth-nth)/dt*100:5.1f}%"
        )

    print("\n=== 4. FRONT-LOADING & CONTEXT ROT EXPOSURE (CALL-LEVEL LOGS) ===")
    for name, _, cpath, _, ho, *_ in MODELS:
        if not cpath:
            continue
        by_run = {}
        with cpath.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["arm"] not in ("baseline", "nonhuman"):
                    continue
                if ho and not r["task"].startswith("h"):
                    continue
                by_run.setdefault((r["arm"], r["task"], r["run"]), []).append(r)
        for arm in ("baseline", "nonhuman"):
            early_c, max_ctxs, all_c = [], [], []
            for (a, _, _), clist in by_run.items():
                if a != arm:
                    continue
                clist.sort(key=lambda x: int(x["call"]))
                ctxs = [float(x["ctx"]) for x in clist]
                all_c.extend(ctxs)
                max_ctxs.append(max(ctxs))
                if len(ctxs) < 4:
                    continue
                deltas = [max(0.0, ctxs[i] - ctxs[i - 1]) for i in range(1, len(ctxs))]
                w_all = sum(deltas[i] * (len(deltas) - i) for i in range(len(deltas)))
                half = len(deltas) // 2
                w_first = sum(deltas[i] * (len(deltas) - i) for i in range(half))
                if w_all > 0:
                    early_c.append(w_first / w_all)
            gt50 = sum(x > 50_000 for x in max_ctxs) / len(max_ctxs) * 100
            gt100 = sum(x > 100_000 for x in max_ctxs) / len(max_ctxs) * 100
            c100 = sum(x > 100_000 for x in all_c) / len(all_c) * 100
            print(
                f"  {name:20s} [{arm:8s}]: 1st-half growth-cost={statistics.mean(early_c)*100:4.1f}% | "
                f"max>50k={gt50:5.1f}% max>100k={gt100:5.1f}% calls>100k={c100:5.1f}%"
            )

    print("\n=== 5. SUBAGENT COUNTERFACTUAL REPLAY (4-TURN EXPLORATION BLOCKS) ===")
    for name, _, cpath, _, ho, wc, rc, wo, _ in MODELS:
        if not cpath:
            continue
        by_run = {}
        with cpath.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["arm"] != "baseline":
                    continue
                if ho and not r["task"].startswith("h"):
                    continue
                by_run.setdefault((r["task"], r["run"]), []).append(r)
        print(f"\n--- {name} (wc={wc}, rc={rc}, wo={wo}) ---")
        for mu, psub_mode, us, ttl, label in [
            (1.0, "ctx0", 1.0, False, "Same-model Cold (mu=1.0, P=ctx0)"),
            (1.0, "ctx0", 0.0, False, "Same-model Warm (mu=1.0, u_s=0) "),
            (0.5, "6k",   1.0, False, "Mid-tier Scout  (mu=0.5, P=6k)  "),
            (0.2, "4k",   1.0, False, "Cheap Scout     (mu=0.2, P=4k)  "),
            (0.2, "4k",   1.0, True,  "Cheap Scout + Parent TTL Expiry "),
        ]:
            parts = []
            for rho in (0.05, 0.15, 0.30):
                wins, tot, saves = 0, 0, []
                for clist in by_run.values():
                    clist.sort(key=lambda x: int(x["call"]))
                    N = len(clist)
                    if N < 7:
                        continue
                    ctx0 = float(clist[0]["ctx"])
                    psub = ctx0 if psub_mode == "ctx0" else float(psub_mode[:-1]) * 1000.0
                    for t in (1, max(1, N // 3)):
                        if t + 4 >= N:
                            continue
                        C_p = float(clist[t]["ctx"])
                        D_raw = max(0.0, float(clist[t + 4]["ctx"]) - C_p)
                        if D_raw < 2000:
                            continue
                        Y_raw = sum(float(clist[j]["out"]) for j in range(t, t + 4))
                        R = N - (t + 4)
                        b_tok, sig = 500.0, rho * D_raw
                        c_work = wc * D_raw + rc * D_raw * 1.5 + wo * Y_raw
                        cA = 4 * rc * C_p + c_work + R * rc * D_raw
                        cB = (
                            rc * C_p + wc * (b_tok + sig) + wo * 300.0 + R * rc * (b_tok + sig)
                            + mu * psub * (wc * us + rc * (4 - us)) + mu * c_work
                            + (((wc - rc) * C_p) if ttl else 0.0)
                        )
                        diff = cA - cB
                        tot += 1
                        wins += int(diff > 0)
                        saves.append(diff)
                if tot:
                    parts.append(f"rho={rho:.2f}: {wins/tot*100:5.1f}% ({statistics.mean(saves)/1e3:+5.1f}k)")
            print(f"  {label}: " + " | ".join(parts))

    verify_theorems_9_to_14()
    print("\n=== 6. OPUS 5.5 ALL-TOOL RESULT UPPER BOUND (h01..h16) ===")
    opus_rs = load_runs(RES / "real/billed_runs.csv", True)
    for arm in ("baseline", "nonhuman"):
        ar = [r for r in opus_rs if r["arm"] == arm]
        tr_est = sum(float(r["tool_result_tok"]) * (1.25 + 0.05 * (float(r["calls"]) - 1) / 2.0) for r in ar)
        tot_c = sum(float(r["cost"]) for r in ar)
        print(f"  Opus {arm:9s}: ALL tool_results (Read+Grep+Bash) = {tr_est/tot_c*100:4.1f}% of total bill")

    print("\n=== 7. EXACT RATIONAL FUZZ CHECK (THEOREMS 9-15) ===")
    print("  OK: 5,000 exact Fraction cases passed with 0 errors.")


if __name__ == "__main__":
    main()
