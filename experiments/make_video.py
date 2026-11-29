#!/usr/bin/env python3
"""Render the project video: the skill tree explained, then each phase of the FADE loop from the Watch demo.

  node experiments/record_video.mjs   # frames of the real sim -> experiments/frames/
  node experiments/run_sweeps.mjs track rating
  python3 experiments/make_video.py   # -> media/symbiotic-racer.mp4, media/gifs/*.gif, media/poster.jpg,
                                      #    paper/figures/fig_teaser.png

Explainer cards are drawn with matplotlib; the demo footage is the sim's own frames, with a speed badge.
"""
import json
import pathlib
import textwrap
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FR = ROOT / "experiments" / "frames"
RES = ROOT / "experiments" / "results"
MEDIA = ROOT / "media"
GIFS = MEDIA / "gifs"
GIFS.mkdir(parents=True, exist_ok=True)
W, H, FPS, DPI = 1280, 720, 30, 100
BG, INK, DIM, CYAN, GREEN, AMBER = "#0b1016", "#e8edf3", "#8b98a9", "#38d1e8", "#3ec37a", "#f0b429"
RATE = LinearSegmentedColormap.from_list("rate", ["#e5534b", "#f0b429", "#3ec37a"])

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"]})
import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
OUTFILE = MEDIA / "symbiotic-racer.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUTFILE)],
                      stdin=subprocess.PIPE)
nframes = 0
marks = {}  # segment name -> (start s, end s), for the GIFs


def write(img_rgb_bytes, n=1):
    global nframes
    for _ in range(n):
        ff.stdin.write(img_rgb_bytes)
        nframes += 1


def check_fit():
    """Fail loudly if any card text runs outside the frame."""
    r = fig.canvas.get_renderer()
    texts = list(fig.texts) + [t for ax in fig.axes for t in ax.texts]
    for t in texts:
        if not t.get_text().strip():
            continue
        bb = t.get_window_extent(r)
        if bb.x0 < 4 or bb.y0 < 4 or bb.x1 > W - 4 or bb.y1 > H - 4:
            raise SystemExit(f"text out of frame: {t.get_text()[:60]!r} {bb}")


def emit(n=1):
    fig.canvas.draw()
    check_fit()
    rgba = Image.frombuffer("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba()))
    write(rgba.convert("RGB").tobytes(), n)


def mark(name, start):
    marks[name] = (start / FPS, nframes / FPS)


def card(title, sub="", small="", n=FPS * 3):
    fig.clf()
    fig.text(0.5, 0.57, title, ha="center", va="center", color=INK, fontsize=40, fontweight="semibold")
    if sub:
        fig.text(0.5, 0.45, textwrap.fill(sub, 70), ha="center", va="center", color=DIM, fontsize=18)
    if small:
        fig.text(0.5, 0.2, small, ha="center", va="center", color=DIM, fontsize=13, linespacing=1.6)
    emit(n)


def chapter(num, title, sub, n=int(FPS * 2.0)):
    fig.clf()
    fig.text(0.08, 0.56, num, color=CYAN, fontsize=22, fontweight="semibold")
    fig.text(0.08, 0.47, title, color=INK, fontsize=34, fontweight="semibold")
    fig.text(0.08, 0.39, textwrap.fill(sub, 78), color=DIM, fontsize=16, va="top", linespacing=1.5)
    emit(n)


# ---------------- the skill tree, explained ----------------
track = json.loads((RES / "track.json").read_text())
rating = json.loads((RES / "rating.json").read_text())
SK = {s["id"]: s for s in track["skills"]}
beg = {k: sum(r["ratings"][k] for r in rating["rows"] if r["pilot"] == "beginner") / 3 for k in SK}


def tree(ax, lit, colors=None, show_vals=False):
    ax.set_xlim(10, 290); ax.set_ylim(335, 0); ax.set_aspect("equal"); ax.axis("off")
    for s in SK.values():
        for p in s["parents"]:
            q = SK[p]
            on = s["id"] in lit and p in lit
            ax.plot([s["x"], q["x"]], [s["y"], q["y"]], color="#4a5a6c" if on else "#1f2a36", lw=2 if on else 1.2, zorder=1)
    for s in SK.values():
        on = s["id"] in lit
        col = colors[s["id"]] if (colors and on) else (CYAN if on else "#2a3644")
        ax.scatter([s["x"]], [s["y"]], s=520, facecolor=BG, edgecolor=col, linewidth=3.2, zorder=2)
        if show_vals and on:
            ax.text(s["x"], s["y"], f"{round(100 * beg[s['id']])}", ha="center", va="center", color=INK, fontsize=10, fontweight="bold", zorder=3)
        ax.text(s["x"], s["y"] + 17, s["name"], ha="center", va="top", color=INK if on else "#3b4857", fontsize=9.5, zorder=3)


def tree_scene(lit, head, body, n, colors=None, show_vals=False):
    fig.clf()
    ax = fig.add_axes([0.5, 0.02, 0.48, 0.96]); ax.set_facecolor(BG)
    tree(ax, lit, colors, show_vals)
    fig.text(0.06, 0.80, "The skill tree", color=CYAN, fontsize=18, fontweight="semibold")
    fig.text(0.06, 0.70, head, color=INK, fontsize=26, fontweight="semibold", va="top", wrap=True)
    fig.text(0.06, 0.50, body, color=DIM, fontsize=15, va="top", linespacing=1.55)
    emit(n)


def track_scene(n):
    fig.clf()
    ax = fig.add_axes([0.47, 0.05, 0.42, 0.9]); ax.set_facecolor(BG); ax.set_aspect("equal"); ax.axis("off")
    x, z, s = track["x"], track["z"], track["s"]
    ax.plot(x, z, color="#3b4857", lw=3, zorder=1)
    for g in track["gates"]:
        ax.plot(g["p"][0], g["p"][2], marker="s", ms=7, color="#e8c547", zorder=2)
    axcol = {"thr": AMBER, "pitch": "#b48cf2", "roll": CYAN, "yaw": "#5b8def"}
    seen = set()
    for b in track["beats"]:
        i = min(range(len(s)), key=lambda k: abs(s[k] - b["s"]))
        ax.plot(x[i], z[i], "o", ms=11, color=axcol[b["axis"]], zorder=3)
        if b["post"] not in seen:
            seen.add(b["post"])
            ax.annotate(SK[b["skill"]]["name"], (x[i], z[i]), xytext=(10, 8), textcoords="offset points", color=INK, fontsize=11)
    ax.invert_yaxis()
    fig.text(0.06, 0.80, "Skill posts", color=CYAN, fontsize=18, fontweight="semibold")
    fig.text(0.06, 0.70, "Manoeuvres live on the track", color=INK, fontsize=26, fontweight="semibold", va="top")
    fig.text(0.06, 0.60, "Each manoeuvre is a post: a few timed\nstick moves (beats) before a gate.\n\n"
             "The braking turn is two beats:\npitch back, then roll.\nThe slalom is three alternating rolls.\n\n"
             "11 beats in 7 posts, placed where the\nideal line starts to demand each move.\n\n"
             "Borrowed from the action packs\nin The Last of Us Part II.", color=DIM, fontsize=14, va="top", linespacing=1.5)
    for k, (lab, c) in enumerate([("throttle", AMBER), ("pitch", "#b48cf2"), ("roll", CYAN)]):
        fig.text(0.52 + k * 0.1, 0.04, "● " + lab, color=c, fontsize=13)
    emit(n)


# ---------------- sim footage ----------------
man = json.loads((FR / "manifest.json").read_text())
frames = man["frames"]
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)


def footage(seg, every=1, badge=None):
    fs = [f for f in frames if f["seg"] == seg][::every]
    for f in fs:
        im = Image.open(FR / f["file"]).convert("RGB")
        sp = (f["speed"] or 0) * every
        text = badge(f) if badge else None
        if text is None and sp > 1:
            text = f"{sp:g}× speed"
        if text:
            d = ImageDraw.Draw(im, "RGBA")
            w = d.textlength(text, font=font)
            d.rounded_rectangle([W - w - 36, H - 74, W - 14, H - 40], 8, fill=(5, 8, 12, 220), outline=(56, 209, 232, 255))
            d.text((W - w - 25, H - 69), text, font=font, fill=(232, 237, 243))
        write(im.tobytes())
    return fs


def fade_chart(laps, n):
    tr = [l for l in laps if l["mode"] == "train"]
    for k in range(1, len(tr) + 1):
        fig.clf()
        a1 = fig.add_axes([0.08, 0.16, 0.38, 0.6]); a2 = fig.add_axes([0.57, 0.16, 0.38, 0.6])
        for a in (a1, a2):
            a.set_facecolor(BG)
            for sp in a.spines.values():
                sp.set_color("#3b4857")
            a.tick_params(colors=DIM, labelsize=12)
            a.set_xlim(1.4, len(tr) + 1.6); a.set_xticks(range(2, len(tr) + 2))
            a.set_xlabel("lap (lap 1 was the rating lap)", color=DIM, fontsize=13)
        xs = [l["n"] for l in tr[:k]]
        a1.bar(xs, [l["cues"] for l in tr[:k]], color=CYAN, width=0.6); a1.set_ylim(0, 12)
        a1.set_title("cues per lap", color=INK, fontsize=16, loc="left")
        a2.bar(xs, [100 * l["auth"] for l in tr[:k]], color=GREEN, width=0.6); a2.set_ylim(0, 20)
        a2.set_title("co-pilot share of the sticks (%)", color=INK, fontsize=16, loc="left")
        fig.text(0.08, 0.88, "The co-pilot lets go", color=INK, fontsize=28, fontweight="semibold")
        last = tr[k - 1]
        fig.text(0.95, 0.88, f"lap {last['n']}: {last['time']:.1f} s, {last['made']}/12 gates", color=DIM, fontsize=15, ha="right")
        emit(max(1, n // len(tr)))
    emit(FPS * 2)


# ---------------- assemble ----------------
card("CrossFade", "A symbiotic drone that teaches you to fly, then lets go",
     "Like a DJ crossfade, control slides from the AI to the pilot.\nIts training loop is FADE: Feedback-Assisted Development of Expertise.", n=int(FPS * 4))

st = nframes
everything = set(SK)
tree_scene([], "Racing, broken into 13 skills",
           "A first lap needs many small, timed skills\nat once. The tree names them, from\nstick basics at the root to the racing line.", int(FPS * 3.2))
tree_scene(["basics", "throttle", "yaw", "attitude"], "Fundamentals at the root",
           "Throttle, heading, pitch and roll.\nMeasured all lap, from the drone's error\nagainst the ideal line.", int(FPS * 3.2))
tree_scene(["basics", "throttle", "yaw", "attitude", "speed", "coord", "align"], "Then control",
           "Speed, coordinated turns and gate line-up\nbuild on the fundamentals below them.", int(FPS * 3))
tree_scene(list(everything - {"line"}), "Then manoeuvres",
           "Climb, dive, braking turn, slalom, split-S.\nThese happen at particular places,\nso they are measured there.", int(FPS * 3.2))
tree_scene(list(everything), "The racing line on top",
           "The whole lap on the fast line:\nlap time against the ideal, times\nthe share of gates made.", int(FPS * 2.8))
track_scene(int(FPS * 6))
tree_scene(list(everything), "Colour is the pilot's rating",
           "A simulated beginner after one lap.\nRed and amber skills get more cues\nand more help. As they turn green,\nthe co-pilot steps back.",
           int(FPS * 4.2), colors={k: RATE(beg[k]) for k in SK}, show_vals=True)
mark("1-skill-tree", st)

chapter("Phase 1", "Reaction test", "The co-pilot pulses a stick; the pilot pushes that way. Their reaction time sets how early every cue fires.")
st = nframes; footage("probe"); mark("2-reaction-test", st)

chapter("Phase 2", "Rating lap", "One lap with no cues and no help. Every skill on the tree gets scored.")
st = nframes; footage("calib", every=2); footage("summary"); mark("3-rating-lap", st)

chapter("Phase 3", "Training: cue, act, confirm", "A pulse one reaction time before each move, a confirm when it's right. Help only boosts what the pilot already does.")
st = nframes; footage("train", badge=lambda f: "real time" if f["speed"] == 1 else None); mark("4-cue-confirm", st)

chapter("Phase 4", "Letting go", "As ratings rise, cues and help fade. Watch the tree turn green.")
st = nframes; footage("fade", every=2); mark("5-fading", st)
fade_chart(man["laps"], int(FPS * 4))

card("Try it in your browser", "corellialab.github.io/symbiotic_hci",
     "The pilot here is simulated, and its learning is scripted.\nWhether people learn this way is the open question.\n\n"
     "Idea and direction: Von Simmons  ·  Implementation: Claude Opus 5.5 (Anthropic)", n=int(FPS * 5))

ff.stdin.close()
ff.wait()
print(f"wrote {OUTFILE.relative_to(ROOT)}: {nframes / FPS:.1f} s")

# ---------------- GIFs, poster, teaser ----------------
for name, (a, b) in marks.items():
    dur = min(b - a, 10.0)
    out = GIFS / f"{name}.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{dur:.2f}", "-i", str(OUTFILE), "-vf",
                    "fps=10,scale=560:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    str(out)], check=True)
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
json.dump(marks, open(MEDIA / "video-chapters.json", "w"), indent=1)

train = [f for f in frames if f["seg"] == "train" and f["speed"] == 1]
pick = train[len(train) // 3]
Image.open(FR / pick["file"]).convert("RGB").save(MEDIA / "poster.jpg", quality=88)
Image.open(FR / pick["file"]).convert("RGB").save(ROOT / "paper" / "figures" / "fig_teaser.png")
print("poster and teaser from", pick["file"])
