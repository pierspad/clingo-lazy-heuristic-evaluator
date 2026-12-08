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
    "gc_noheur":  dict(label="Baseline",   color="#E69F00", marker="X", ls=(0, (1, 1.4))),
    "gc":         dict(label="GC",   color="#D62728", marker="o", ls=(0, (5, 1.6))),
    "ga":         dict(label="GA",    color="#8C564B", marker="^", ls=(0, (3, 1.2))),
    "lc":         dict(label="LC",     color="#9467BD", marker="D", ls=(0, (6, 1.4, 1, 1.4))),
    "la":         dict(label="LA",      color="#1E9E50", marker="s", ls="solid"),
    "alpha":      dict(label="Alpha Qh",                 color="#1F5FBF", marker="*", ls="solid"),
    "alpha_dom":  dict(label="Alpha dom",                color="#56B4E9", marker="p", ls=(0, (4, 1.4))),
}

STYLE["la_prolog"] = dict(label="LA Prolog", color="#6A3C91", marker="v", ls=(0, (2, 1)))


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


def total_time_chart(agg, tidy, family, filename):
    """Same metric, limits and censoring convention for all three families.

    Draw the first timeout in each consecutive block at the censoring limit.
    Its upward arrow denotes a lower bound, not a measured completion time.
    Keep the next solved sample (notably PUP LC N=100) in the same curve.
    """
    import numpy as np
    fig, ax = plt.subplots(figsize=(4.15, 3.65))
    settings = ["gc_noheur", "gc", "ga", "lc", "la", "la_prolog", "alpha"]
    for variant in settings:
        backend = "alpha-qh" if variant == "alpha" else "prolog" if variant == "la_prolog" else "native"
        setting = "la" if variant == "la_prolog" else variant
        raw = tidy[(tidy.machine == "hpc") & (tidy.family == family)
                   & (tidy.backend == backend) & (tidy.setting == setting)]
        samples = agg[(agg.family == family) & (agg.backend == backend)
                      & (agg.setting == setting)].set_index("size")["time"]
        flags = raw[raw.measure == "timeout"].set_index("size")["value"].astype(float)
        sizes = sorted(raw["size"].unique())
        values, censored = [], []
        previous_timeout = False
        for size in sizes:
            if size in samples.index:
                values.append(float(samples.loc[size]))
                previous_timeout = False
            elif size in flags.index and flags.loc[size] > 0:
                # Avoid a fictitious plateau of completed runs at 600 seconds.
                values.append(np.nan if previous_timeout else 600.0)
                if not previous_timeout:
                    censored.append(size)
                previous_timeout = True
            else:
                values.append(np.nan)
                previous_timeout = False
        st = STYLE[variant]
        ax.plot(sizes, values, color=st["color"], linestyle=st["ls"],
                linewidth=2 if variant == "la" else 1.3, label=st["label"],
                zorder=4 if variant == "la" else 3)
        solved_sizes = [n for n in sizes if n in samples.index]
        ax.scatter(solved_sizes, [samples.loc[n] for n in solved_sizes],
                   marker=st["marker"], color=st["color"],
                   s=24 if variant == "alpha" else 13,
                   edgecolors="white", linewidths=.35, zorder=5)
        for size in censored:
            ax.annotate("", xy=(size, 900), xytext=(size, 600),
                        arrowprops=dict(arrowstyle="->", color=st["color"], lw=1.2),
                        zorder=6)
    ax.set_yscale("log")
    ax.set_ylim(.1 if family == "PUP" else .015, 1300)
    ax.set_yticks(([.1] if family == "PUP" else [.02, .1]) + [1, 10, 100, 600])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    step = 10 if family == "BSP" else 20 if family == "PUP" else 2
    maximum = 200 if family != "HRP" else 20
    ax.set_xlim(step * .65, maximum + step * .4)
    ax.set_xticks(range(step if family != "BSP" else 20, maximum + 1,
                       20 if family != "HRP" else 2))
    ax.set_xlabel(f"{family} instance size " + ("n" if family == "BSP" else "N"))
    ax.set_ylabel("Total time (s, log scale)")
    ax.set_title("C++, Prolog and Alpha Qh: total time", loc="left", color="#173044", pad=35)
    ax.axhline(600, color="#516777", lw=.7, ls=":", zorder=1)
    ax.text(.99, .98, "600 s limit", transform=ax.transAxes,
            ha="right", va="top", fontsize=6, color="#516777")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=STYLE[v]["color"], linestyle=STYLE[v]["ls"],
                      marker=STYLE[v]["marker"], markersize=3.5, label="LA C++" if v == "la" else STYLE[v]["label"])
               for v in settings]
    ax.legend(handles=handles, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.01),
              ncol=4, fontsize=6.5, columnspacing=1.6, borderaxespad=0)
    fig.text(.13, -.015, "Upward arrows: timeout (≥600 s). Lines guide the eye.",
             fontsize=6, color="#516777")
    save(fig, filename)


def main():
    tidy = pr.load_tidy(REPO / "clingo_hpc_graphs/results.xml")
    agg = pr.aggregate(tidy, "hpc")

    total_time_chart(agg, tidy, "BSP", "bsp_total.pdf")
    total_time_chart(agg, tidy, "PUP", "pup_wall.pdf")
    total_time_chart(agg, tidy, "HRP", "hrp_total.pdf")

    # ---- Slide 8: PUP wall time + peak memory -------------------------
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.35))
    pup = ["gc_noheur", "gc", "ga", "lc", "la", "alpha"]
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
    fig.legend(h, lab, loc="upper center", ncol=6, frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    save(fig, "pup_time_mem.pdf")



if __name__ == "__main__":
    main()
