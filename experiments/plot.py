#!/usr/bin/env python3
"""Make the paper figures from experiments/results/*.json -> paper/figures/*.png

  node experiments/run_sweeps.mjs all
  python3 experiments/plot.py
"""
import json
import math
import pathlib
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize, LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
FIG = ROOT / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#2b2d35", "#6b6e78", "#e4e1d8"
GOLD, TEAL, PLUM, RED, BLUE, GREEN = "#c99a1e", "#2f8f88", "#7a5c9e", "#c4453c", "#3d63d8", "#3a9a5b"
COND = {"hlaif": ("HLAIF (help + cues, fading)", TEAL), "nofade": ("Help + cues, never fading", GOLD), "none": ("No help, no cues", MUTED)}
ASSIST = {"off": ("Off", MUTED), "adaptive": ("Adaptive (intent-gated)", TEAL), "full": ("Full (co-pilot flies)", PLUM)}
AXCOL = {"thr": GOLD, "pitch": PLUM, "roll": TEAL, "yaw": BLUE}
SPEED = LinearSegmentedColormap.from_list("spd", ["#3d63d8", "#2fb3c9", "#3a9a5b", "#d4ac16", "#e2561b"])
RATE = LinearSegmentedColormap.from_list("rate", ["#c4453c", "#e0a11b", "#3a9a5b"])

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.titleweight": "bold",
                     "axes.titlesize": 9.5, "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 220})


def load(name):
    return json.loads((RES / f"{name}.json").read_text())


def mstd(vals):
    m = sum(vals) / len(vals)
    return m, math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals))


def save(fig, name):
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


# ---------------- track: top-down + elevation, coloured by reference speed, with skill posts ----------------
def fig_track():
    T = load("track")
    fig = plt.figure(figsize=(6.8, 4.1))
    ax = fig.add_axes([0.0, 0.25, 0.86, 0.75])
    pts = list(zip(T["x"], T["z"]))
    segs = [[pts[i], pts[(i + 1) % len(pts)]] for i in range(len(pts))]
    norm = Normalize(min(T["v"]), max(T["v"]))
    lc = LineCollection(segs, cmap=SPEED, norm=norm, linewidths=3)
    lc.set_array(T["v"])
    ax.add_collection(lc)
    for i, g in enumerate(T["gates"]):
        h = math.radians(g["h"]); rx, rz = -math.sin(h), math.cos(h)
        ax.plot([g["p"][0] - 1.9 * rx, g["p"][0] + 1.9 * rx], [g["p"][2] - 1.9 * rz, g["p"][2] + 1.9 * rz], color=INK, lw=2.2, solid_capstyle="butt")
        ax.text(g["p"][0] + 4.5 * rx + 2, g["p"][2] + 4.5 * rz, f"G{i}", fontsize=7.5, color=INK, ha="center", va="center", fontweight="bold")
    for b in T["beats"]:
        k = min(range(len(T["s"])), key=lambda j: abs(T["s"][j] - b["s"]))
        ax.plot(T["x"][k], T["z"][k], "o", ms=5.5, mfc=GREEN, mec="white", mew=0.8, zorder=5)
    ax.set_aspect("equal"); ax.invert_yaxis(); ax.axis("off")
    ax.set_xlim(min(T["x"]) - 10, max(T["x"]) + 10)
    ax.plot([], [], "o", mfc=GREEN, mec="white", label="skill post (beat onset)"); ax.plot([], [], "-", color=INK, lw=2, label="gate")
    ax.legend(loc="upper left", fontsize=7.5, bbox_to_anchor=(0.0, 1.0))
    cax = fig.add_axes([0.88, 0.35, 0.018, 0.5])
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=SPEED), cax=cax)
    cb.set_label("reference speed (m/s)", fontsize=8); cb.outline.set_visible(False)
    ax2 = fig.add_axes([0.06, 0.04, 0.8, 0.17])
    ax2.plot(T["s"], T["y"], color=INK, lw=1.4)
    for g in T["gates"]:
        ax2.axvline(g["s"], color=GRID, lw=0.8, zorder=0)
    ax2.set_ylabel("altitude (m)", fontsize=8); ax2.set_xlabel("distance along reference line s (m)", fontsize=8); ax2.set_xlim(0, T["L"])
    save(fig, "fig_track.png")


# ---------------- signals: speed profile and the four axis-demand signals with beat onsets ----------------
def fig_signals():
    T = load("track")
    fig, axs = plt.subplots(5, 1, figsize=(6.8, 5.6), sharex=True, gridspec_kw={"height_ratios": [1.3, 1, 1, 1, 1]})
    axs[0].plot(T["s"], T["v"], color=INK, lw=1.5)
    axs[0].set_ylabel("v (m/s)")
    for g in T["gates"]:
        for a in axs:
            a.axvline(g["s"], color=GRID, lw=0.8, zorder=0)
        axs[0].text(g["s"], max(T["v"]) + 0.8, f"G{T['gates'].index(g)}", ha="center", fontsize=6.5, color=MUTED)
    labels = {"thr": "throttle\nvert. m/s²", "pitch": "pitch\nalong m/s²", "roll": "roll\nside m/s²", "yaw": "yaw\nrad/s"}
    for a, k in zip(axs[1:], ["thr", "pitch", "roll", "yaw"]):
        a.plot(T["s"], T["sig"][k], color=AXCOL[k], lw=1.2)
        a.axhline(0, color=MUTED, lw=0.6)
        a.set_ylabel(labels[k], fontsize=7.5)
        for b in T["beats"]:
            if b["axis"] == k:
                a.axvline(b["s"], color=GREEN, lw=1.4)
                a.plot([b["sPeak"]], [b["sign"] * b["peak"]], "v" if b["sign"] < 0 else "^", color=AXCOL[k], ms=5)
    axs[-1].set_xlabel("distance along reference line s (m)")
    axs[-1].set_xlim(0, T["L"])
    axs[0].plot([], [], color=GREEN, lw=1.4, label="beat onset (post)"); axs[0].legend(loc="lower right", fontsize=7)
    fig.align_ylabels(axs)
    save(fig, "fig_signals.png")


# ---------------- skill tree drawn twice: a beginner's and an expert's ratings after one lap ----------------
def draw_tree(ax, skills, ratings, title):
    pos = {s["id"]: (s["x"], -s["y"]) for s in skills}
    for s in skills:
        for p in s["parents"]:
            ax.plot([pos[s["id"]][0], pos[p][0]], [pos[s["id"]][1], pos[p][1]], color="#c9c5ba", lw=1.4, zorder=1)
    for s in skills:
        r = ratings.get(s["id"])
        c = RATE(r) if r is not None else "#bbbbbb"
        ax.scatter(*pos[s["id"]], s=430, color="white", edgecolor=c, linewidth=3, zorder=2)
        ax.text(*pos[s["id"]], "–" if r is None else f"{round(r * 100)}", ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=3, color=INK)
        ax.text(pos[s["id"]][0], pos[s["id"]][1] - 19, s["name"], ha="center", va="top", fontsize=6.2, color=INK, zorder=3)
    ax.set_title(title, fontsize=9)
    ax.set_xlim(5, 295); ax.set_ylim(-340, 0); ax.axis("off"); ax.set_aspect("equal")


def fig_tree():
    T, R = load("track"), load("rating")
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 4.0))
    for ax, who, title in [(axs[0], "beginner", "Simulated beginner, after one rating lap"), (axs[1], "expert", "Expert controller, after one rating lap")]:
        rows = [r for r in R["rows"] if r["pilot"] == who]
        avg = {k: sum(r["ratings"][k] for r in rows) / len(rows) for k in R["skills"]}
        draw_tree(ax, T["skills"], avg, title)
    save(fig, "fig_tree.png")


# ---------------- rating heatmap ----------------
def fig_rating():
    R, T = load("rating"), load("track")
    names = {s["id"]: s["name"] for s in T["skills"]}
    order = ["basics", "throttle", "yaw", "attitude", "speed", "coord", "align", "climb", "dive", "brake", "slalom", "splits", "line"]
    M = [[sum(r["ratings"][k] for r in R["rows"] if r["pilot"] == p) / len(SEEDS(R, p)) for p in R["pilots"]] for k in order]
    fig, ax = plt.subplots(figsize=(5.2, 3.9))
    ax.grid(False)
    im = ax.imshow(M, cmap=RATE, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(R["pilots"]))); ax.set_xticklabels(R["pilots"], fontsize=8)
    ax.set_yticks(range(len(order))); ax.set_yticklabels([names[k] for k in order], fontsize=8)
    for i in range(len(order)):
        for j in range(len(R["pilots"])):
            ax.text(j, i, f"{round(M[i][j] * 100)}", ha="center", va="center", fontsize=7, color="white" if M[i][j] < 0.35 or M[i][j] > 0.8 else INK)
    cb = fig.colorbar(im, ax=ax, fraction=0.04); cb.set_label("rating after one lap", fontsize=8); cb.outline.set_visible(False)
    ax.set_xlabel("synthetic pilot (better →, mirrored left to right)")
    ax.invert_xaxis()
    save(fig, "fig_rating.png")


def SEEDS(R, p):
    return [r for r in R["rows"] if r["pilot"] == p]


# ---------------- assistance: lap time, gates and authority share ----------------
def fig_assist():
    A = load("assist")
    pil = A["pilots"][::-1]
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.4))
    for k, (key, lab) in enumerate([("time", "lap time (s)"), ("made", "gates made (of 12)"), ("auth", "co-pilot authority share")]):
        ax = axs[k]
        for mode, (name, col) in ASSIST.items():
            ms = [mstd([r[key] for r in A["rows"] if r["pilot"] == p and r["assist"] == mode]) for p in pil]
            ax.errorbar(range(len(pil)), [m for m, _ in ms], yerr=[s for _, s in ms], color=col, marker="o", ms=3.5, lw=1.5, capsize=2, label=name)
        ax.set_xticks(range(len(pil))); ax.set_xticklabels(pil, rotation=35, fontsize=7.5, ha="right")
        ax.set_title(lab)
    axs[0].axhline(30.78, color=INK, ls=":", lw=1); axs[0].text(4, 31.5, "reference", fontsize=7, color=INK, ha="right", va="bottom")
    axs[0].legend(fontsize=7, loc="upper right")
    save(fig, "fig_assist.png")


# ---------------- cue lead ----------------
def fig_lead():
    L = load("lead")
    xs = L["offsets"]
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.3))
    ms = [mstd([r["late"] for r in L["rows"] if r["off"] == o]) for o in xs]
    axs[0].errorbar(xs, [m for m, _ in ms], yerr=[s for _, s in ms], color=TEAL, marker="o", ms=3.5, lw=1.5, capsize=2)
    axs[0].axhline(0, color=MUTED, lw=0.8); axs[0].axvline(0, color=GOLD, lw=1, ls="--")
    axs[0].set_xlabel("lead offset added to RT + ½SD + 0.1 s (s)"); axs[0].set_ylabel("response time vs onset (s)\n(negative = early)")
    axs[0].set_title("When the stick moves, relative to the post")
    ms = [mstd([r["made"] for r in L["rows"] if r["off"] == o]) for o in xs]
    axs[1].errorbar(xs, [m for m, _ in ms], yerr=[s for _, s in ms], color=PLUM, marker="o", ms=3.5, lw=1.5, capsize=2)
    axs[1].axvline(0, color=GOLD, lw=1, ls="--")
    axs[1].set_xlabel("lead offset (s)"); axs[1].set_ylabel("gates made (of 12)"); axs[1].set_title("Gates made, no assist")
    save(fig, "fig_lead.png")


# ---------------- training over laps ----------------
def fig_training():
    D = load("training")
    laps = sorted({r["lap"] for r in D["rows"]})
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.6))
    panels = [("time", "lap time (s)"), ("auth", "co-pilot authority share"), ("cues", "cues per lap"), ("meanRating", "mean skill rating")]
    for ax, (key, lab) in zip(axs, panels):
        for cond in ["none", "nofade", "hlaif"]:
            name, col = COND[cond]
            ms = [mstd([r[key] for r in D["rows"] if r["cond"] == cond and r["lap"] == l]) for l in laps]
            ax.errorbar(laps, [m for m, _ in ms], yerr=[s for _, s in ms], color=col, marker="o", ms=2.8, lw=1.4, capsize=1.5, label=name)
        ax.set_title(lab); ax.set_xlabel("lap"); ax.set_xticks([1, 4, 7, 10])
    axs[0].axhline(30.78, color=INK, ls=":", lw=1)
    axs[0].axvspan(0.6, 1.4, color=GRID, zorder=0); axs[0].text(1.5, 33.5, "rating lap", rotation=90, fontsize=6.5, ha="center", va="top", color=MUTED)
    handles, labels = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, 0.0))
    save(fig, "fig_training.png")


if __name__ == "__main__":
    fig_track(); fig_signals(); fig_tree(); fig_rating(); fig_assist(); fig_lead(); fig_training()
