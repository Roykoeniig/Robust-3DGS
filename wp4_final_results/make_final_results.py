"""Writes everything in this folder from the records of the experiment (no GPU needed):   python wp4_final_results/make_final_results.py"""
import csv, json, shutil, statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent / "experiments/wp4-v4-pilot/outputs"
load = lambda p: json.loads((E / p).read_text(encoding="utf-8"))
SPLITS = {"val": load("final_v23/final_v23.json")["metrics"], "test": load("final_v23/final_v23_test.json")["metrics"]}
LEVELS, PLACED, ORB_TEST = (load("diagnostics/" + f)["rows"] if "rows" in load("diagnostics/" + f) else load("diagnostics/" + f) for f in ("orb_levels.json", "orb_placement.json", "orb_levels_test.json"))
SCENES, SEEDS = {"fr1": "desk", "fr3": "office"}, (4, 5, 6)
METHODS = {"frozen": "Frozen", "plain": "Frozen, no exposure gain", "nf": "Method A", "orb": "ORB-SLAM3", "b6": "Method B"}
KIND = {"rot": "旋转抖动", "trans": "平移抖动", "mix": "混合抖动", "yaw": "朝向漂移", "dtr": "平移漂移", "exp": "曝光", "blur": "模糊"}
CONDS = ["clean"] + [k + l for k in ("rot", "trans", "mix", "yaw", "dtr") for l in "345"] + ["exp3", "exp4", "exp5", "blur6", "rot5+trans3", "rot3+trans5"]
CONDS += ["mix%s+yaw%s" % (l, l) for l in "345"] + ["mix%s+dtr%s" % (l, l) for l in "345"] + ["mix3+exp3", "mix4+exp4", "mix5+exp5", "mix3+blur3", "mix4+blur4", "mix5+blur6", "yaw3+exp3", "yaw4+exp4", "yaw5+exp5", "yaw5+blur6"]
name = lambda c: "Clean" if c == "clean" else " + ".join(KIND[p[:-1]] + " L" + p[-1] for p in c.split("+"))


def score(split, c, m, s, k):
    """scores of one run and the errors of its training poses, or None"""
    if m != "orb":
        r = SPLITS[split].get("%s|%s|%s|%d" % (c, m, s, k))
        return r and {"psnr": r["psnr"], "ssim": r["ssim"], "lpips": r["lpips"], "centre_cm": r.get("centre_rmse_cm"), "rot_deg": r.get("rot_rms_deg")}
    cell = "%s k%d" % (SCENES[s], k)
    lv, pl = LEVELS[cell].get(c), PLACED[cell].get(c + " | weighted")
    r = ORB_TEST[cell].get(c) if split == "test" else (pl or lv)
    err = lv["rms"] if lv else (None, None)
    return r and {"psnr": r["psnr"], "ssim": r.get("ssim"), "lpips": r.get("lpips"), "centre_cm": err[0], "rot_deg": err[1]}


ALL = {(sp, c, m, s, k): r for sp in SPLITS for c in CONDS for m in METHODS for s in SCENES for k in SEEDS if (r := score(sp, c, m, s, k))}
vals = lambda sp, c, m, s, q="psnr": [ALL[sp, c, m, s, k][q] for k in SEEDS if (sp, c, m, s, k) in ALL and ALL[sp, c, m, s, k][q] is not None]
med = lambda v: st.median(v) if len(v) == 3 else None
delta = lambda sp, c, a, b, s: med([ALL[sp, c, a, s, k]["psnr"] - ALL[sp, c, b, s, k]["psnr"] for k in SEEDS if (sp, c, a, s, k) in ALL and (sp, c, b, s, k) in ALL])
num = lambda x, d=2: "–" if x is None else "%.*f" % (d, x)
sig = lambda x: "–" if x is None else "0" if abs(x) < 0.005 else ("%+.2f" % x).replace("-", "−")
two = lambda f, fmt=num: "–" if f("fr1") is None and f("fr3") is None else "%s / %s" % (fmt(f("fr1")), fmt(f("fr3")))


def write(file, head, rows):
    with open(HERE / file, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows])


def main():
    q = ("psnr", "ssim", "lpips", "centre_cm", "rot_deg")
    cut = lambda x: "" if x is None else "%.4f" % x
    write("scores_per_seed.csv", ["split", "condition", "method", "scene", "seed", *q], [[sp, c, METHODS[m], SCENES[s], k, *(cut(r[x]) for x in q)] for (sp, c, m, s, k), r in ALL.items()])
    write("scores_median.csv", ["split", "condition", "method", "scene", *q, "psnr_minus_frozen"],
          [[sp, c, METHODS[m], SCENES[s], *(cut(med(vals(sp, c, m, s, x))) for x in q), cut(delta(sp, c, m, "frozen", s))] for sp in SPLITS for c in CONDS for m in METHODS for s in SCENES if len(vals(sp, c, m, s)) == 3])
    t = load("final_v23/final_times.json")["seconds"]
    write("times_s.csv", ["step", *SCENES.values()], [[a, b["fr1"], b["fr3"]] for a, b in t.items()])
    for f in ("wp4_results_compact", "wp4_examples_column"):
        for e in (".pdf", ".png"): shutil.copyfile(HERE.parent / "report_wp4/figures" / (f + e), HERE / (f + e))
    has = lambda c, m: all(len(vals("test", c, m, s)) == 3 for s in SCENES)
    MAIN = [c for c in CONDS if c not in ("exp3", "exp4") and (c == "clean" or "3" not in c or c in ("rot5+trans3", "rot3+trans5"))]
    psnr = table(["条件", "Frozen", "Method A", "ORB-SLAM3", "Method B"], [[name(c), *(two(lambda s: med(vals("test", c, m, s))) for m in ("frozen", "nf", "orb", "b6"))] for c in MAIN if has(c, "b6")])
    gain = table(["条件", "对 Frozen，验证集", "对 Frozen，测试集", "对 Method A，测试集", "对 ORB-SLAM3，测试集"],
                 [[name(c), two(lambda s: delta("val", c, "b6", "frozen", s), sig), *(two(lambda s: delta("test", c, "b6", m, s), sig) for m in ("frozen", "nf", "orb"))] for c in MAIN if has(c, "b6")])
    expo = table(["条件", "验证集", "测试集"], [[name(c), *(two(lambda s: delta(sp, c, "frozen", "plain", s), sig) for sp in SPLITS)] for c in ("clean", "exp3", "exp4", "exp5")])
    err = lambda c, m: "–" if not vals("val", c, m, "fr1", "centre_cm") else "%s、%s" % (two(lambda s: med(vals("val", c, m, s, "centre_cm")), lambda x: num(x, 1)), two(lambda s: med(vals("val", c, m, s, "rot_deg"))))
    pose = table(["条件", "输入（Frozen）", "Method A", "ORB-SLAM3", "Method B"], [[name(c), *(err(c, m) for m in ("frozen", "nf", "orb", "b6"))] for c in ("rot5", "trans5", "mix5", "yaw4", "yaw5", "dtr4", "dtr5", "mix5+yaw5", "mix5+dtr5")])
    lp = table(["条件", "Frozen", "Method A", "ORB-SLAM3", "Method B"], [[name(c), *(two(lambda s: med(vals("test", c, m, s, "lpips")), lambda x: num(x, 3)) for m in ("frozen", "nf", "orb", "b6"))] for c in ("clean", "rot5", "trans5", "mix5", "yaw5", "dtr5", "mix5+yaw5", "mix5+dtr5")])
    sec = lambda *k: " / ".join("%d" % (sum(t[x][s] for x in k) + 0.5) for s in SCENES)
    cost = table(["步骤", "秒，desk / office"], [["训练 Frozen", sec("training frozen")], ["训练 Method A", sec("training nf")], ["Method B：图像匹配（相邻帧加回环）", sec("match", "loop match")],
                  *(["Method B：修正位姿，%s" % n, sec("solve %s one core" % c)] for n, c in (("Clean", "clean"), ("旋转抖动 L5", "rot5"), ("朝向漂移 L5", "yaw5")))])
    doc = (HERE / "README.template.md").read_text(encoding="utf-8")
    for a, b in {"PSNR": psnr, "GAIN": gain, "EXPO": expo, "POSE": pose, "LPIPS": lp, "COST": cost}.items(): assert "{{%s}}" % a in doc; doc = doc.replace("{{%s}}" % a, b)
    (HERE / "README.md").write_text(doc, encoding="utf-8", newline="\n")
    print(len(ALL), "runs written"); print(doc)


if __name__ == "__main__":
    main()
