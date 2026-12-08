#!/usr/bin/env python3
"""Vector (PDF) figures for the defense slides (discussione.tex).

Reads the HPC campaign (clingo_hpc_graphs/results.xml) through the loader of
tools/plot_results.py and writes one PDF per slide figure next to this file.

Palette used consistently on every slide:
    gc_noheur  amber   (unguided baseline)
    gc         red     (standard clingo heuristics)
    ga         brown   (ground simulation of Alpha semantics)
    lc         purple  (lazy, conservative guards)
    la         green   (lazy, Alpha semantics -- this thesis)
    alpha_qh   blue    (external solver Alpha), alpha_dom light blue
Alpha is deliberately blue so it cannot be mistaken for the red clingo curve.

Usage (needs matplotlib + pandas):
    python presentazione/figures/make_figures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "test_folder/benchmark_folder_clingo/tools"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import plot_results as pr  # noqa: E402

for f in ("texgyreheros-regular.otf", "texgyreheros-bold.otf"):
    p = Path("/usr/share/texmf-dist/fonts/opentype/public/tex-gyre") / f
    if p.exists():
        font_manager.fontManager.addfont(str(p))

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["TeX Gyre Heros", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 7.5,
    "axes.titlesize": 8,
    "axes.labelsize": 7.5,
    "legend.fontsize": 6.8,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "axes.edgecolor": "#516777",
    "axes.labelcolor": "#173044",
    "xtick.color": "#516777",
    "ytick.color": "#516777",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#DDE3E8",
    "grid.linewidth": 0.5,
    "pdf.fonttype": 3,
})

STYLE = {
    "gc_noheur":  dict(label="Baseline (no domain heuristic)",   color="#E69F00", marker="X", ls=(0, (1, 1.4))),
    "gc":         dict(label="gc (native ground)",   color="#D62728", marker="o", ls=(0, (5, 1.6))),
    "ga":         dict(label="ga (ground simulation)",    color="#8C564B", marker="^", ls=(0, (3, 1.2))),
    "lc":         dict(label="lc (lazy, conservative)",     color="#9467BD", marker="D", ls=(0, (6, 1.4, 1, 1.4))),
    "la":         dict(label="la (lazy, Alpha-like)",      color="#1E9E50", marker="s", ls="solid"),
    "alpha":      dict(label="Alpha (qh)",                 color="#1F5FBF", marker="*", ls="solid"),
    "alpha_dom":  dict(label="Alpha (dom)",                color="#56B4E9", marker="p", ls=(0, (4, 1.4))),
}


def series(agg, family, setting, metric, backend="native"):
    be = "alpha-qh" if setting.startswith("alpha") else backend
    s = agg[(agg.family == family) & (agg.setting == setting) & (agg.backend == be)]
    s = s[["size", metric]].dropna().sort_values("size")
    # LC solves N=100 after timing out at N=80. Preserve missing sizes so
    # the curve does not imply a successful run through the timeout.
    if family == "PUP" and setting == "lc":
        s = s.set_index("size").reindex(range(20, 201, 20)).reset_index()
    return s["size"].to_numpy(), s[metric].to_numpy()


def draw(ax, agg, family, settings, metric, scale=1.0):
    for v in settings:
        x, y = series(agg, family, v, metric)
        if len(x) == 0:
            continue
        st = STYLE[v]
        lw = 2.2 if v == "la" else 1.4
        ax.plot(x, y * scale, color=st["color"], marker=st["marker"], linestyle=st["ls"],
                linewidth=lw, markersize=3.6 if v != "alpha" else 5.5,
                markeredgecolor="white", markeredgewidth=0.4, label=st["label"],
                zorder={"la": 5, "ga": 6}.get(v, 3))


def save(fig, name):
    out = HERE / name
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", out.relative_to(REPO))


def main():
    tidy = pr.load_tidy(REPO / "clingo_hpc_graphs/results.xml")
    agg = pr.aggregate(tidy, "hpc")

    # ---- Slide 7: BSP solving time ------------------------------------
    fig, ax = plt.subplots(figsize=(4.15, 3.65))
    draw(ax, agg, "BSP", ["gc", "gc_noheur", "ga", "lc", "la"], "solving")
    ax.set_xlabel("BSP size n")
    ax.set_ylabel("Solving time (s)")
    ax.set_title("C++ backend: solving time", loc="left", color="#173044")
    ax.annotate("ga: timeout\nfrom n = 70", xy=(60, 136), xytext=(72, 100), fontsize=6,
                color="#394A58", bbox=dict(boxstyle="round,pad=0.3", fc="#E3E7EB", ec="none"),
                arrowprops=dict(arrowstyle="-", color="#687783", lw=0.7))
    ax.annotate("gc: timeout\nfrom n = 140", xy=(130, 180), xytext=(134, 225), fontsize=6,
                color=STYLE["gc"]["color"], arrowprops=dict(arrowstyle="-", color="#D62728", lw=0.6))
    ax.text(14, 24, "la: n choices, 0 conflicts", fontsize=6.3, color=STYLE["la"]["color"],
            fontweight="bold")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "bsp_solving.pdf")

    # PUP main slide: total time supports one matched Alpha reference point.
    fig, ax = plt.subplots(figsize=(4.15, 3.65))
    draw(ax, agg, "PUP", ["gc_noheur", "gc", "lc", "la"], "time")
    ax.set_xlabel("PUP instance size N")
    ax.set_ylabel("Total time (s)")
    ax.set_title("C++ backend: total time", loc="left", color="#173044")
    ax.set_ylim(-15, 675)
    ax.set_xlim(15, 205)
    ax.set_xticks(range(20, 201, 20))
    for variant, first, text_xy in [("gc", 80, (23, 515)), ("gc_noheur", 100, (112, 565))]:
        st = STYLE[variant]
        ax.scatter([first], [600], color=st["color"], marker="^", s=30, zorder=6)
        ax.annotate(f"{'Baseline' if variant == 'gc_noheur' else variant}: timeout\nfrom N = {first}", xy=(first, 600), xytext=text_xy,
                    fontsize=7, color="#8F2D32", arrowprops=dict(arrowstyle="-", color="#516777", lw=.7))
    # Isolated reference at the same instance size and with the same metric.
    alpha_x, alpha_y = series(agg, "PUP", "alpha", "time")
    reference = next((float(y) for x, y in zip(alpha_x, alpha_y) if x == 200), None)
    if reference is not None:
        ax.scatter([200], [reference], marker="*", s=75,
                   color=STYLE["alpha"]["color"], edgecolors="white", linewidths=.4,
                   label="Alpha Qh (N=200)", zorder=8)
        ax.annotate("Alpha Qh", xy=(200, reference), xytext=(142, 65),
                    fontsize=7, color=STYLE["alpha"]["color"],
                    arrowprops=dict(arrowstyle="-", color=STYLE["alpha"]["color"], lw=.7))
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0, .59))
    save(fig, "pup_wall.pdf")

    # ---- Slide 8: PUP wall time + peak memory -------------------------
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.35))
    pup = ["gc", "gc_noheur", "ga", "la", "alpha"]
    draw(a1, agg, "PUP", pup, "time")
    a1.set_title("Total wall-clock time", loc="left", color="#173044")
    a1.set_ylabel("Time (s)")
    draw(a2, agg, "PUP", pup, "mem", scale=1 / 1024)
    a2.set_title("Peak memory (RSS)", loc="left", color="#173044")
    a2.set_ylabel("Memory (GB)")
    limit_gb = 30000 / 1024
    a2.axhline(limit_gb, color="#999", lw=0.8, ls="--")
    a2.text(22, limit_gb + 0.6, "30,000 MB limit", fontsize=6, color="#777")
    for a in (a1, a2):
        a.set_xlabel("PUP instance size N")
        a.set_xticks(range(20, 201, 30))
    h, lab = a1.get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    save(fig, "pup_time_mem.pdf")

    # ---- Slide 9: HRP choices (log) -----------------------------------
    fig, ax = plt.subplots(figsize=(4.15, 3.65))
    draw(ax, agg, "HRP", ["gc_noheur", "gc", "la"], "choices")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(
        lambda v, _p: f"{v:,.0f}" if v < 1e6 else f"{v/1e6:.0f}M"))
    ax.set_xlabel("HRP instance size (persons N)")
    ax.set_ylabel("Solver choices (log scale)")
    ax.set_title("C++ backend: choices to first solution", loc="left", color="#173044")
    ax.set_xticks(range(2, 21, 2))
    ax.legend(frameon=False, loc="upper left")
    save(fig, "hrp_choices.pdf")


if __name__ == "__main__":
    main()
