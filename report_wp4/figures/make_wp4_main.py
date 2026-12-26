#!/usr/bin/env python3
"""The two result figures of the main text with the final Method B (b6, rule 23.42) and ORB-SLAM3 in the weighted placement (rule 23.41):
    wp4_results_final   a: PSNR against the size of the error, b: errors of the training poses at L5
    wp4_examples_final  one evaluation view of the desk scene, Rotation L5
Reads final_v23.json, diagnostics/orb_levels.json and ../data/renders_final (both from scripts/explore/orb_levels.py).  Method A has no runs at L3 and L4 yet; its line is dotted there and becomes
solid when the scores exist.   python make_wp4_main.py"""
import json
import statistics as st
import make_results as R
from make_results import plt, np, Line2D, INK, INK2, GRID, SURF, SEEDS, SCENES, NAME, STYLE
ORB = json.load(open(R.DATA.parent.parent / "diagnostics" / "orb_levels.json", encoding="utf-8"))["rows"]
CFG = {"frozen": "frozen", "nf": "nf", "ext": "ext", "e1h": "b6"}          # style -> configuration
KINDS = [("rot", "Rotation jitter"), ("trans", "Translation jitter"), ("mix", "Mixed jitter"), ("yaw", "Heading drift"), ("dtr", "Translation drift")]
ORDER = ("frozen", "nf", "ext", "e1h")
LABEL = {**{q: STYLE[q][0] for q in ORDER}, "nf": "Method A (H)"}

def get(cid, q, s, key):
    """the three seeds, or None"""
    if q == "ext":
        v = [ORB["%s k%d" % (NAME[s], k)].get(cid) for k in SEEDS]
        return None if any(x is None for x in v) else [x["psnr"] if key == "psnr" else x["rms"][key == "rot_rms_deg"] for x in v]
    v = [R.val(cid, CFG[q], s, k, key) for k in SEEDS]
    return None if any(x is None for x in v) else v

def results(name="wp4_results_final", H=4.1, a=(0.42, 2.33), b0=2.86, foot=0.34, ylab="PSNR relative to Clean [dB]", lb=2.66):
    """a: top and bottom of the curves, b0: top of the lower part, foot: its lower margin, lb: letter b, all in inches from the top (foot from the bottom)"""
    fig = plt.figure(figsize=(6.8, H))
    top = fig.add_gridspec(2, 5, left=0.078, right=0.968, top=1 - a[0] / H, bottom=1 - a[1] / H, wspace=0.08, hspace=0.12)
    ymid = 1 - sum(a) / 2 / H
    for r, s in enumerate(SCENES):
        for c, (kd, title) in enumerate(KINDS):
            ax = fig.add_subplot(top[r, c]); cids = ["clean"] + ["%s%d" % (kd, l) for l in (3, 4, 5)]; base = get("clean", "frozen", s, "psnr")
            ax.axhline(0, color="#b9bec4", lw=0.7, zorder=1)
            for z, q in enumerate(ORDER):
                _, col, mk, ms = STYLE[q]; pts = [(i, [a - b for a, b in zip(v, base)]) for i, v in ((i, get(x, q, s, "psnr")) for i, x in enumerate(cids)) if v]
                if len(pts) < 2: continue
                for (i, a), (j, b) in zip(pts, pts[1:]):
                    whole = j == i + 1
                    if whole: ax.fill_between([i, j], [min(a), min(b)], [max(a), max(b)], color=col, alpha=0.15, lw=0, zorder=2)
                    ax.plot([i, j], [st.median(a), st.median(b)], color=col, lw=1.5 if whole else 1.0, ls="-" if whole else (0, (1, 2)), zorder=3 + z)
                for i, d in pts: ax.plot(i, st.median(d), mk, ms=ms * 0.8, color=col, mec=SURF, mew=0.6, zorder=8 + z)
            ax.set_xlim(-0.3, 3.3), ax.set_ylim(-11.9, 0.9), ax.set_yticks([-10, -5, 0]); ax.yaxis.set_major_formatter(lambda x, p: R.text_minus(R.tick(x)))
            ax.set_xticks(range(4), ["Clean", "L3", "L4", "L5"] if r else [""] * 4, fontsize=7.5); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True); ax.tick_params(length=0, labelsize=7.5, pad=2)
            if c: ax.set_yticklabels([])
            for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
            if not r: ax.set_title(title, fontsize=8.5, pad=3)
            if c == 4: ax.text(1.05, 0.5, "%s scene" % NAME[s], rotation=270, ha="left", va="center", fontsize=8.5, transform=ax.transAxes)
    fig.text(0.012, ymid, ylab, rotation=90, ha="center", va="center", fontsize=8.5)
    low = fig.add_gridspec(1, 4, left=0.155, right=0.968, top=1 - b0 / H, bottom=foot / H, wspace=0.1)
    rows = [("clean", "Clean")] + [(k + "5", t) for k, t in KINDS]
    for c, (key, s) in enumerate((k, s) for k in ("centre_rmse_cm", "rot_rms_deg") for s in SCENES):
        ax = fig.add_subplot(low[0, c])
        for y, (cid, _) in enumerate(rows):
            m = {q: st.median(v) for q in ORDER for v in [get(cid, q, s, key)] if v}; ax.plot([min(m.values()), max(m.values())], [y, y], color="#d3d6da", lw=1.0, zorder=2, solid_capstyle="round")
            for z, q in enumerate(ORDER):
                if q in m: v = get(cid, q, s, key); ax.plot([min(v), max(v)], [y, y], color=STYLE[q][1], lw=1.1, zorder=3)          # range of the seeds
                if q in m: ax.plot(m[q], y, STYLE[q][2], ms=STYLE[q][3] * 0.9, color=STYLE[q][1], mec=SURF, mew=0.6, zorder=4 + z, clip_on=False)
        top_ = 21 if key[0] == "c" else 9.2; ax.set_xlim(-0.03 * top_, top_), ax.set_ylim(len(rows) - 0.5, -0.5); ax.set_xticks([0, 5, 10, 15, 20] if key[0] == "c" else [0, 2, 4, 6, 8])
        ax.set_yticks(range(len(rows)), [t for _, t in rows] if c == 0 else [""] * len(rows), fontsize=8, color=INK); ax.tick_params(length=0, labelsize=7.5, pad=2)
        if c == 0: ax.tick_params(axis="y", labelsize=8)
        ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True); [sp.set_visible(False) for sp in ax.spines.values()]
        ax.set_title("%s scene" % NAME[s], fontsize=8.5, pad=3)
    b = low[0, 0].get_position(fig), low[0, 1].get_position(fig), low[0, 2].get_position(fig), low[0, 3].get_position(fig)
    fig.text((b[0].x0 + b[1].x1) / 2, 0.03 / H, "centre error at L5 [cm]", ha="center", va="bottom", fontsize=8.5); fig.text((b[2].x0 + b[3].x1) / 2, 0.03 / H, r"rotation error at L5 [$^\circ$]", ha="center", va="bottom", fontsize=8.5)
    fig.legend(handles=[Line2D([], [], color=STYLE[q][1], marker=STYLE[q][2], ms=STYLE[q][3] * 0.9, mec=SURF, mew=0.6, lw=1.5, label=LABEL[q]) for q in ORDER], loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.523, 1.012), handlelength=2.0, columnspacing=2.0, fontsize=8.5)
    R.letter(fig, 0.004, 1 - 0.2 / H, "a"), R.letter(fig, 0.004, 1 - lb / H, "b"); R.save(fig, name)

def examples():
    from matplotlib.patches import Rectangle
    from PIL import Image
    D = R.ROOT / "data/renders_final"; idx = {e["config"]: e for e in json.load(open(D / "index.json"))}; (px, py), (x0, y0) = CROP
    cols = [("image", "camera image"), ("frozen", "Frozen"), ("nf", "Method A (H)"), ("ext", "ORB-SLAM3"), ("b6", "Method B")]; FW, g = 6.8, 0.006; w = (1 - 4 * g) / 5; hi = w * FW * 0.75; FH = 0.19 + 2 * hi + 0.045; fig = plt.figure(figsize=(FW, FH)); y = 1 - 0.19 / FH
    for c, (cfg, title) in enumerate(cols):
        im = np.array(Image.open(D / idx[cfg]["file"])); a = fig.add_axes([c * (w + g), y - hi / FH, w, hi / FH]); b = fig.add_axes([c * (w + g), 0, w, hi / FH]); a.imshow(im, interpolation="antialiased"); a.set_title(title, fontsize=8.5, pad=3)
        a.add_patch(Rectangle((x0, y0), 160, 120, fill=False, ec="white", lw=1.6)), a.add_patch(Rectangle((x0, y0), 160, 120, fill=False, ec=INK, lw=0.7)); b.imshow(im[y0:y0 + 120, x0:x0 + 160], interpolation="bicubic")
        for col, lw in (("white", 1.7), ("#d6006c", 0.8)): b.axvline(px - x0, color=col, lw=lw), b.axhline(py - y0, color=col, lw=lw)
        b.set_xlim(-0.5, 159.5), b.set_ylim(119.5, -0.5)
        if idx[cfg]["psnr"]: a.text(0.97, 0.05, "%.1f dB" % idx[cfg]["psnr"], transform=a.transAxes, ha="right", va="bottom", fontsize=7.5, color="white", bbox=dict(boxstyle="round,pad=0.22", fc=(0, 0, 0, 0.62), ec="none"))
        for q in (a, b): q.set_xticks([]), q.set_yticks([]), [sp.set_visible(False) for sp in q.spines.values()]
    R.save(fig, "wp4_examples_final"); print("view", idx["image"]["view"])

def examples_column():
    """the same view in one column: the camera image and five enlarged parts"""
    from matplotlib.patches import Rectangle
    from PIL import Image
    D = R.ROOT / "data/renders_final"; idx = {e["config"]: e for e in json.load(open(D / "index.json"))}; (px, py), (x0, y0) = CROP
    W, g, t = 3.4, 0.03, 0.16; w = (W - 2 * g) / 3; h = w * 0.75; FH = 2 * (h + t); fig = plt.figure(figsize=(W, FH))
    for i, (cfg, title) in enumerate([("image", "camera image"), ("image", "camera image, enlarged"), ("frozen", "Frozen"), ("nf", "Method A (H)"), ("ext", "ORB-SLAM3"), ("b6", "Method B")]):
        r, c = divmod(i, 3); im = np.array(Image.open(D / idx[cfg]["file"])); a = fig.add_axes([c * (w + g) / W, 1 - (r + 1) * (h + t) / FH, w / W, h / FH]); a.set_title(title, fontsize=7.5, pad=2)
        if i == 0:
            a.imshow(im, interpolation="antialiased"); a.add_patch(Rectangle((x0, y0), 160, 120, fill=False, ec="white", lw=1.6)), a.add_patch(Rectangle((x0, y0), 160, 120, fill=False, ec=INK, lw=0.7))
        else:
            a.imshow(im[y0:y0 + 120, x0:x0 + 160], interpolation="bicubic")
            for col, lw in (("white", 1.7), ("#d6006c", 0.8)): a.axvline(px - x0, color=col, lw=lw), a.axhline(py - y0, color=col, lw=lw)
            a.set_xlim(-0.5, 159.5), a.set_ylim(119.5, -0.5)
            if idx[cfg]["psnr"]: a.text(0.97, 0.05, "%.1f dB" % idx[cfg]["psnr"], transform=a.transAxes, ha="right", va="bottom", fontsize=7, color="white", bbox=dict(boxstyle="round,pad=0.2", fc=(0, 0, 0, 0.62), ec="none"))
        a.set_xticks([]), a.set_yticks([]), [sp.set_visible(False) for sp in a.spines.values()]
    R.save(fig, "wp4_examples_column")

CROP = (274, 257), (190, 193)                 # landmark pixel and corner of the 160 x 120 part in the shown view
if __name__ == "__main__":
    results(); examples()                     # for the first tab of wp4_sixth.html
    results("wp4_results_compact", 3.25, (0.38, 1.82), 2.23, 0.32, "PSNR rel. to Clean [dB]", 2.08); examples_column()      # for wp4_new.tex
