"""Render README charts (light + dark SVG) from published results/.
usage: python3 scripts/charts.py -> assets/*.svg

Reads:
  - results/real/                 (Claude Opus 5.5, Claude Code, pre-registered)
  - results/real_gemini_neon/     (Gemini 4 Neon XHigh, Antigravity CLI, generalisation)
  - results/real_gemini_hydrogen/ (Gemini 4 Hydrogen XHigh, Antigravity CLI, cross-tier)
  - results/real_deepseek_1214/   (DeepSeek V4.1 Flash-1214, Claude Code, generalisation)
  - results/real_gpt_astra/       (GPT-6.3 Astra High, Codex CLI, cross-harness)
Palette: nonhuman brand system (Ink / Bone / Volt Dark / Moss Light / high-contrast Orange comparator / model accents).
"""
import csv, json, math, os, random, statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, OUT = os.path.join(ROOT, "results"), os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

THEME = {
    "light": dict(
        t1="#09090b", t2="#3f3f46", t3="#71717a", grid="#e4e4e7", gap="#ffffff",
        brand="#4d7c0f", comp="#ea580c",
        model_opus="#2563eb", model_neon="#4d7c0f", model_hydro="#7c3aed", model_ds="#0891b2", model_astra="#be185d",
        s=["#2563eb", "#ea580c", "#059669", "#d97706"],
        tile="#faf9f5", border="#e4e4e7",
    ),
    "dark": dict(
        t1="#faf9f5", t2="#d4d4d8", t3="#8e8e98", grid="#242429", gap="#0d1117",
        brand="#c8ff2e", comp="#f97316",
        model_opus="#60a5fa", model_neon="#c8ff2e", model_hydro="#a78bfa", model_ds="#22d3ee", model_astra="#f472b6",
        s=["#60a5fa", "#f97316", "#34d399", "#fbbf24"],
        tile="#111114", border="#27272a",
    ),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
ARMS = ["baseline", "ponytail", "nonhuman"]
NAME = {"baseline": "No skill", "ponytail": "Ponytail", "nonhuman": "nonhuman"}
TASKS = [f"h{i:02d}" for i in range(1, 17)]
REPO_GROUPS = [
    ("ansible/ansible", [f"h{i:02d}" for i in range(1, 7)]),
    ("internetarchive/openlibrary", [f"h{i:02d}" for i in range(7, 13)]),
    ("qutebrowser/qutebrowser", [f"h{i:02d}" for i in range(13, 17)]),
]


def load_dataset(subdir, grades_file, *, cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=True):
    d = os.path.join(RES, subdir)
    runs = {(r["task"], r["arm"]): r for r in csv.DictReader(open(os.path.join(d, "billed_runs.csv"))) if r["task"] in TASKS}
    grades = {}
    for l in open(os.path.join(d, grades_file)):
        g = json.loads(l)
        if "excluded" not in g:
            grades[(g["task"], g["arm"])] = g
    valid = [t for t in TASKS if grades.get((t, "gold"), {}).get("resolved")]
    cost = lambda r: float(r["in"]) + cw_w * float(r["cw"]) + cr_w * float(r["cr"]) + out_w * float(r["out"])
    tot = {a: sum(cost(runs[(t, a)]) for t in valid) for a in ARMS}
    rel = {a: tot[a] / tot["baseline"] for a in ARMS}
    # Match scripts/verify.py RNG stream order (seed 0 before looping over ARMS)
    rng = random.Random(0)
    ci = {}
    for a in ARMS:
        bs = sorted(
            sum(cost(runs[(t, a)]) for t in s) / sum(cost(runs[(t, "baseline")]) for t in s)
            for s in (rng.choices(valid, k=len(valid)) for _ in range(10000))
        )
        ci[a] = (1.0, 1.0) if a == "baseline" else (bs[250], bs[9749])
    calls = {a: st.mean(float(runs[(t, a)]["calls"]) for t in valid) for a in ARMS}
    resolved = {a: sum(bool(grades[(t, a)]["resolved"]) for t in valid) for a in ARMS}
    cheaper = {a: sum(cost(runs[(t, a)]) < cost(runs[(t, "baseline")]) for t in valid) for a in ARMS}
    per_task = {t: {a: cost(runs[(t, a)]) / cost(runs[(t, "baseline")]) for a in ARMS} for t in valid}

    parts = {a: {"prefix": [], "growth": [], "output": [], "thinking": []} for a in ARMS}
    calls_path = os.path.join(d, "billed_calls.csv")
    if os.path.exists(calls_path):
        by = {}
        for c in csv.DictReader(open(calls_path)):
            if c["task"] in valid:
                by.setdefault((c["task"], c["arm"]), []).append(
                    {k: (float(v) if k not in ("agent", "task", "arm") else v) for k, v in c.items()}
                )
        for (t, a), L in by.items():
            L.sort(key=lambda x: x["call"])
            N, P = len(L), L[0]["ctx"]
            th = out_w * sum(x["think"] for x in L)
            out_vis = out_w * sum(x["out"] for x in L) - th
            if has_cw:
                pref = cr_w * N * P + (cw_w - cr_w) * L[0]["cw"]
                grow = sum(x["in"] for x in L) + cw_w * sum(x["cw"] for x in L[1:]) + cr_w * (sum(x["cr"] for x in L) - N * P + L[0]["cw"])
            else:
                pref = L[0]["in"] + cr_w * L[0]["cr"] + cr_w * sum(min(P, x["cr"]) for x in L[1:])
                grow = sum(x["in"] for x in L[1:]) + cr_w * sum(max(0.0, x["cr"] - P) for x in L[1:])
            parts[a]["prefix"].append(pref)
            parts[a]["growth"].append(grow)
            parts[a]["output"].append(out_vis)
            parts[a]["thinking"].append(th)
    else:
        for t in valid:
            for a in ARMS:
                r = runs[(t, a)]
                N, P = float(r["calls"]), float(r["ctx0"])
                in_t, cr_t, out_t, th_t = float(r["in"]), float(r["cr"]), float(r["out"]), float(r["think"])
                pref = P + cr_w * (N - 1.0) * P
                grow = (in_t - P) + cr_w * (cr_t - (N - 1.0) * P)
                th = out_w * th_t
                out_vis = out_w * (out_t - th_t)
                parts[a]["prefix"].append(pref)
                parts[a]["growth"].append(grow)
                parts[a]["output"].append(out_vis)
                parts[a]["thinking"].append(th)

    anat = {a: {k: st.mean(v) for k, v in parts[a].items()} for a in ARMS}
    return dict(valid=valid, tot=tot, rel=rel, ci=ci, calls=calls, resolved=resolved, cheaper=cheaper, per_task=per_task, anat=anat)


OPUS = load_dataset("real", "grades_heldout.jsonl", cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=True)
NEON = load_dataset("real_gemini_neon", "grades_neon.jsonl", cw_w=1.0, cr_w=0.05, out_w=5.0, has_cw=False)
HYDRO = load_dataset("real_gemini_hydrogen", "grades_hydrogen.jsonl", cw_w=1.0, cr_w=0.05, out_w=5.0, has_cw=False)
DS1214 = load_dataset("real_deepseek_1214", "grades_ds_1214.jsonl", cw_w=1.0, cr_w=0.02, out_w=4.0, has_cw=False)
ASTRA = load_dataset("real_gpt_astra", "grades_astra.jsonl", cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=False)


def bar(x0, y, w, h, color, r=3):
    """Horizontal bar, square at x0, rounded at right end."""
    if w <= 0:
        return ""
    if w <= r or r <= 0:
        return f'<rect x="{x0:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" fill="{color}"/>'
    x1 = x0 + w
    return (
        f'<path d="M{x0:.1f},{y:.1f} H{x1-r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y+r:.1f} '
        f'V{y+h-r:.1f} Q{x1:.1f},{y+h:.1f} {x1-r:.1f},{y+h:.1f} H{x0:.1f} Z" fill="{color}"/>'
    )


def text(x, y, s, fill, size=13, weight=400, anchor="start", halo=None, halo_w=3, mono=False):
    h = f' stroke="{halo}" stroke-width="{halo_w}" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    ff = f' font-family="{MONO}"' if mono else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{ff}{h}>{s}</text>'


def optic_dots(cx, cy, color):
    """Tri-optic brand motif (3 circular dots in an inverted triangle)."""
    return (
        f'<circle cx="{cx:.1f}" cy="{cy-2.4:.1f}" r="1.8" fill="{color}"/>'
        f'<circle cx="{cx-2.6:.1f}" cy="{cy+2.0:.1f}" r="1.8" fill="{color}"/>'
        f'<circle cx="{cx+2.6:.1f}" cy="{cy+2.0:.1f}" r="1.8" fill="{color}"/>'
    )


def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}" role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n'
    )


def _model_card_body(T, x, y, cw, ch, title, sub, D, accent):
    lo, hi = D["ci"]["nonhuman"]
    ci_txt = f"{lo:.2f}–{hi:.2f}"
    d_res = D["resolved"]["nonhuman"] - D["resolved"]["baseline"]
    res_lab = f"resolved ({d_res:+d})" if d_res else "resolved"
    b = f'<rect x="{x+0.5:.1f}" y="{y+0.5:.1f}" width="{cw-1:.1f}" height="{ch-1}" rx="10" fill="{T["tile"]}" stroke="{T["border"]}" stroke-width="1"/>'
    b += f'<rect x="{x+20:.1f}" y="{y+0.5:.1f}" width="52" height="2.5" rx="1" fill="{accent}"/>'
    b += optic_dots(x + 24, y + 24.5, T["brand"])
    b += text(x + 36, y + 29, title, T["t1"], 14, 650)
    b += text(x + cw - 20, y + 28, sub, T["t3"], 11, 400, "end")
    pct = f"{(D['rel']['nonhuman'] - 1) * 100:+.0f}%".replace("-", "−")
    b += text(x + 20, y + 83, pct, T["brand"], 34, 750, mono=True)
    b += text(x + 124, y + 66, "billed cost vs no skill", T["t2"], 12.5, 500)
    b += text(x + 124, y + 83, f"{D['rel']['nonhuman']:.2f}× ({ci_txt}) · Ponytail {D['rel']['ponytail']:.2f}×", T["t3"], 11, mono=True)
    b += f'<line x1="{x+20:.1f}" y1="{y+102:.1f}" x2="{x+cw-20:.1f}" y2="{y+102:.1f}" stroke="{T["grid"]}" stroke-width="1"/>'
    cols = [
        (f"{D['resolved']['nonhuman']}/{len(D['valid'])}", res_lab),
        (f"{D['calls']['baseline']:.1f} → {D['calls']['nonhuman']:.1f}", "calls / run"),
        (f"{D['cheaper']['nonhuman']}/{len(D['valid'])}", "tasks cheaper"),
    ]
    xs = [x + 20, x + 162, x + 324]
    for cx, (val, lab) in zip(xs, cols):
        b += text(cx, y + 127, val, T["t1"], 14, 650, mono=True)
        b += text(cx, y + 144, lab, T["t3"], 11)
    return b


def _request_card_body(T, x, y, cw, ch):
    b = f'<rect x="{x+0.5:.1f}" y="{y+0.5:.1f}" width="{cw-1:.1f}" height="{ch-1}" rx="10" fill="{T["tile"]}" stroke="{T["t3"]}" stroke-opacity="0.55" stroke-width="1" stroke-dasharray="5,4"/>'
    b += f'<rect x="{x+20:.1f}" y="{y+0.5:.1f}" width="52" height="2.5" rx="1" fill="{T["brand"]}" opacity="0.75"/>'
    b += optic_dots(x + 24, y + 24.5, T["t3"])
    b += text(x + 36, y + 29, "Request a model to benchmark", T["t1"], 14, 650)
    b += text(x + cw - 20, y + 28, "GitHub Issue ↗", T["brand"], 11, 600, "end")
    b += text(x + 20, y + 79, "+ Next?", T["t1"], 28, 700, mono=True)
    b += text(x + 152, y + 66, "Sonnet · Qwen · Kimi · GLM · Llama", T["t2"], 12, 500)
    b += text(x + 152, y + 83, "Cursor · Windsurf · Cline · OpenCode", T["t3"], 11, mono=True)
    b += f'<line x1="{x+20:.1f}" y1="{y+102:.1f}" x2="{x+cw-20:.1f}" y2="{y+102:.1f}" stroke="{T["grid"]}" stroke-width="1"/>'
    b += text(x + 20, y + 127, "16 tasks", T["t1"], 14, 650, mono=True)
    b += text(x + 20, y + 144, "SWE-Bench Pro", T["t3"], 11)
    b += text(x + 162, y + 127, "Vote / PR", T["t1"], 14, 650, mono=True)
    b += text(x + 162, y + 144, "negative results welcome", T["t3"], 11)
    b += text(x + cw - 20, y + 127, "Open issue →", T["brand"], 13.5, 700, "end", mono=True)
    b += text(x + cw - 20, y + 144, "click card", T["t3"], 11, 400, "end")
    return b


def hero_specs(T):
    return [
        ("opus", "Claude Opus 5.5", "Claude Code · pre-registered", OPUS, T["model_opus"]),
        ("neon", "Gemini 4 Neon XHigh", "Antigravity CLI · generalisation", NEON, T["model_neon"]),
        ("hydrogen", "Gemini 4 Hydrogen XHigh", "Antigravity CLI · cross-tier", HYDRO, T["model_hydro"]),
        ("deepseek", "DeepSeek V4.1 Flash-1214", "Claude Code · generalisation", DS1214, T["model_ds"]),
        ("astra", "GPT-6.3 Astra High", "Codex CLI · cross-harness", ASTRA, T["model_astra"]),
    ]


def hero(T):
    specs = hero_specs(T)
    w, gap, ch = 900, 14, 164
    cw = (w - gap) / 2  # 443px each in a symmetric 2x3 grid
    h = 3 * ch + 2 * gap
    b = ""
    for i, (_, title, sub, D, accent) in enumerate(specs):
        col, row = i % 2, i // 2
        b += _model_card_body(T, col * (cw + gap), row * (ch + gap), cw, ch, title, sub, D, accent)
    b += _request_card_body(T, cw + gap, 2 * (ch + gap), cw, ch)
    return svg(w, h, b, "nonhuman headline results across 5 models and request-a-model CTA")


def hero_cards(T):
    cw, ch = 443, 164
    out = {}
    for slug, title, sub, D, accent in hero_specs(T):
        body = _model_card_body(T, 0, 0, cw, ch, title, sub, D, accent)
        out[f"card-{slug}"] = svg(cw, ch, body, f"nonhuman on {title}")
    out["card-request"] = svg(cw, ch, _request_card_body(T, 0, 0, cw, ch), "Request a model to benchmark on GitHub Issues")
    return out


def anatomy(T):
    keys = [("prefix", "Prefix re-read"), ("growth", "Context growth"), ("output", "Visible output"), ("thinking", "Thinking")]
    w, left, right, bh, band = 900, 96, 214, 20, 32
    bar_w = w - left - right
    h = 738
    b = text(0, 18, "Where the bill goes (per run, normalised to each model's No skill = 100%)", T["t1"], 15, 650)
    b += text(0, 37, "exact 4-term accounting on 16 held-out SWE-Bench Pro tasks · fewer calls and smaller tool output shrink the bill", T["t3"], 12)
    lx = 0
    for i, (_, lab) in enumerate(keys):
        b += f'<rect x="{lx:.1f}" y="52" width="10" height="10" rx="2" fill="{T["s"][i]}"/>'
        b += text(lx + 15, 61, lab, T["t2"], 12)
        lx += 15 + len(lab) * 7.4 + 26

    panels = [
        (88, "Claude Opus 5.5", "Claude Code · 1 / 1.25 cw / 0.05 cr / 5 out", OPUS, T["model_opus"]),
        (220, "Gemini 4 Neon XHigh", "Antigravity CLI · $3 / $0.15 / $15 per 1M (1 / 0.05 cr / 5 out)", NEON, T["model_neon"]),
        (352, "Gemini 4 Hydrogen XHigh", "Antigravity CLI · $1.50 / $0.075 / $7.50 per 1M (1 / 0.05 cr / 5 out)", HYDRO, T["model_hydro"]),
        (484, "DeepSeek V4.1 Flash-1214", "Claude Code · $0.30 / $0.006 / $1.20 peak (1 / 0.02 cr / 4 out)", DS1214, T["model_ds"]),
        (616, "GPT-6.3 Astra High", "Codex CLI · $8 / $0.40 / $40 per 1M (1 / 0.05 cr / 5 out)", ASTRA, T["model_astra"]),
    ]
    for y0, title, sub, D, accent in panels:
        b += f'<rect x="0" y="{y0-10}" width="4" height="13" rx="2" fill="{accent}"/>'
        b += text(11, y0 + 1, title, T["t1"], 13, 650)
        b += text(w - 2, y0 + 1, sub, T["t3"], 11.5, 400, "end")
        totals = {a: sum(D["anat"][a].values()) for a in ARMS}
        sx = bar_w / max(totals.values())
        for r, a in enumerate(ARMS):
            y = y0 + 14 + r * band
            x = left
            is_nh = a == "nonhuman"
            b += text(left - 12, y + 14.5, NAME[a], T["brand"] if is_nh else T["t2"], 12.5, 700 if is_nh else 400, "end")
            for i, (k, _) in enumerate(keys):
                ww = D["anat"][a][k] * sx
                last = i == len(keys) - 1
                b += bar(x, y, max(0.0, ww - (0 if last else 1.5)), bh, T["s"][i], 3.5 if last else 0)
                x += ww
            delta = f" ({(D['rel'][a] - 1)*100:+.0f}%)".replace("-", "−") if a != "baseline" else ""
            b += text(
                x + 10, y + 14.5,
                f"{totals[a]/1e3:,.0f}k · {D['calls'][a]:.1f} calls{delta}",
                T["brand"] if is_nh else T["t2"], 11.5, 650 if is_nh else 400, mono=is_nh
            )
    return svg(w, h, b, "Billed cost decomposition per run on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High")


def by_task(T):
    w = 1210
    bh, bgap, band, group_hdr = 8.5, 2.5, 26, 24
    top = 88
    all_vals = [
        D["per_task"][t][a]
        for D in (OPUS, NEON, HYDRO, DS1214, ASTRA)
        for t in TASKS
        for a in ("nonhuman", "ponytail")
    ]
    xmax = max(1.4, math.ceil(max(all_vals) * 10) / 10 + 0.05)
    xs = [42, 276, 510, 744, 978]
    pw = 194
    sx = pw / xmax

    y_cursor = top
    layout = []
    for gname, gtasks in REPO_GROUPS:
        layout.append(("group", gname, y_cursor))
        y_cursor += group_hdr
        for t in gtasks:
            layout.append(("task", t, y_cursor))
            y_cursor += band
        y_cursor += 6
    bottom = y_cursor - 6
    h = bottom + 28

    b = text(0, 18, "Billed cost per held-out task relative to no skill", T["t1"], 15, 650)
    b += text(0, 36, "16 SWE-Bench Pro Python tasks (h01–h16) · Opus 16/16 · Neon 16/16 · Hydrogen 16/16 · DeepSeek 13/16 (+1) · Astra 15/16 (+1)", T["t3"], 12)
    lx = w - 186
    for i, (a, c) in enumerate([("nonhuman", T["brand"]), ("ponytail", T["comp"])]):
        b += f'<rect x="{lx + i*96}" y="9" width="10" height="10" rx="2" fill="{c}"/>'
        b += text(lx + 15 + i * 96, 18, NAME[a], T["t1"] if a == "nonhuman" else T["t2"], 12, 600 if a == "nonhuman" else 400)

    panels = [
        (xs[0], "Claude Opus 5.5", f"{OPUS['rel']['nonhuman']:.2f}× · pt {OPUS['rel']['ponytail']:.2f}×", OPUS, T["model_opus"]),
        (xs[1], "Gemini 4 Neon XHigh", f"{NEON['rel']['nonhuman']:.2f}× · pt {NEON['rel']['ponytail']:.2f}×", NEON, T["model_neon"]),
        (xs[2], "Gemini 4 Hydrogen XHigh", f"{HYDRO['rel']['nonhuman']:.2f}× · pt {HYDRO['rel']['ponytail']:.2f}×", HYDRO, T["model_hydro"]),
        (xs[3], "DeepSeek Flash-1214", f"{DS1214['rel']['nonhuman']:.2f}× · pt {DS1214['rel']['ponytail']:.2f}×", DS1214, T["model_ds"]),
        (xs[4], "GPT-6.3 Astra High", f"{ASTRA['rel']['nonhuman']:.2f}× · pt {ASTRA['rel']['ponytail']:.2f}×", ASTRA, T["model_astra"]),
    ]
    for px0, ptitle, psub, D, accent in panels:
        b += f'<rect x="{px0}" y="51" width="4" height="23" rx="2" fill="{accent}"/>'
        b += text(px0 + 9, 61, ptitle, T["t1"], 11.5, 650)
        b += text(px0 + 9, 74, psub, T["t3"], 10, 400, mono=True)
        ticks = [i / 2 for i in range(math.floor(xmax * 2) + 1)] if xmax < 3 else list(range(math.floor(xmax) + 1))
        for tick in ticks:
            if tick > xmax + 1e-6:
                continue
            gx = px0 + tick * sx
            b += f'<line x1="{gx:.1f}" y1="{top-4}" x2="{gx:.1f}" y2="{bottom}" stroke="{T["grid"]}" stroke-width="1"/>'
            b += text(gx, bottom + 15, f"{tick:.2g}×" if tick else "0", T["t3"], 10, anchor="middle", mono=True)
        x1 = px0 + 1.0 * sx
        b += f'<line x1="{x1:.1f}" y1="{top-6}" x2="{x1:.1f}" y2="{bottom+2}" stroke="{T["t3"]}" stroke-width="1.4" stroke-dasharray="3,2"/>'

    for kind, item, y in layout:
        if kind == "group":
            for px0 in xs:
                b += f'<line x1="{px0}" y1="{y+19}" x2="{px0+pw}" y2="{y+19}" stroke="{T["grid"]}" stroke-width="0.7"/>'
            b += text(2, y + 14, item, T["t3"], 10.5, 600, halo=T["gap"], halo_w=3, mono=True)
        else:
            t = item
            b += text(xs[0] - 8, y + bh + bgap / 2 + 3.5, t, T["t2"], 10.5, 500, "end", mono=True)
            for px0, _, _, D, _ in panels:
                v = D["per_task"][t]["nonhuman"]
                vp = D["per_task"][t]["ponytail"]
                b += bar(px0, y, v * sx, bh, T["brand"], 2.5)
                b += text(px0 + v * sx + 3.5, y + bh - 0.5, f"{v:.2f}×", T["t1"], 9, 650, halo=T["gap"], halo_w=2.5, mono=True)
                b += bar(px0, y + bh + bgap, vp * sx, bh, T["comp"], 2.5)
                b += text(px0 + vp * sx + 3.5, y + 2 * bh + bgap - 0.5, f"{vp:.2f}×", T["t2"], 8.5, 500, halo=T["gap"], halo_w=2.5, mono=True)
    return svg(w, h, b, "Billed cost per held-out task on Claude Opus 5.5, Gemini 4 Neon XHigh, Gemini 4 Hydrogen XHigh, DeepSeek V4.1 Flash-1214, and GPT-6.3 Astra High")


for mode, T in THEME.items():
    for name, fn in (("hero", hero), ("cost-anatomy", anatomy), ("cost-per-task", by_task)):
        open(os.path.join(OUT, f"{name}-{mode}.svg"), "w").write(fn(T))
    for cname, csvg in hero_cards(T).items():
        open(os.path.join(OUT, f"{cname}-{mode}.svg"), "w").write(csvg)
print("Rendered:", sorted(os.listdir(OUT)))
