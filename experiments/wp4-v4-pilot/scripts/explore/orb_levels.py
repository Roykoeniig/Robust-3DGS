"""post hoc, for the figures of the report: ORB-SLAM3 in the weighted placement (rule 23.41, orb_placement.weighted) at every level.  Its map is the same in every condition, so this is rendering only.
Writes the RMS errors of the placed trajectory (orb_placement.json holds medians over the images) for all rows, and the strict scores of the rows that were not scored there.
    orb_levels.py <bundle> <out.json> <folder for the example>
The example: one validation view of the desk scene, Rotation L5, seed k6, for Frozen, Method A (H), ORB-SLAM3 (weighted) and Method B; the view whose PSNR values are closest to the medians of the four."""
import sys, os, json, math
from pathlib import Path
import orb_placement as OP
import numpy as np
from scipy.spatial.transform import Rotation
PS, AS, DL, W, PK = OP.PS, OP.AS, OP.DL, OP.W, OP.PK
R = Path(__file__).resolve().parents[2] / "outputs"; M = json.loads((R / "final_v23/final_v23.json").read_text())["metrics"]; OLD = json.loads((R / "diagnostics/orb_placement.json").read_text())["rows"]
KINDS, NONE = ("rot", "trans", "mix", "yaw", "dtr"), [DL.NONE, DL.NONE]; ROWS = ["clean"] + ["%s%d" % (a, b) for a in KINDS for b in (3, 4, 5)]
def cell(c, s, k): return M["%s|frozen|%s|%d" % (c, s, k)]["run"][:-len("_frozen")]
def rms(P, G):
    a = Rotation.from_matrix(G[:, :3, :3].transpose(0, 2, 1) @ P[:, :3, :3]).magnitude(); return [100 * float(np.sqrt((np.linalg.norm(P[:, :3, 3] - G[:, :3, 3], axis=1) ** 2).mean())), float(np.degrees(np.sqrt((a ** 2).mean())))]
def main():
    from robust3dgs.v4p import ext_place as EP
    laws = {r["run"]: (r["law"] or NONE, r["measured_again"]) for f in ("sixth_version_main.json", "sixth_version_lower.json") for r in json.loads((R / "diagnostics" / f).read_text())}; res, keep = {}, None
    for s, name in (("fr1", "desk"), ("fr3", "office")):
        G = PS.load(s, "clean"); tt = np.asarray(np.load(PK / s / ("%s_clean" % s) / "train/X.npz", allow_pickle=False)["timestamps"], np.float64)
        for k in (4, 5, 6):
            run = "%s_clean_k%d_ext" % (s, k); P, _ = AS.trained_poses(PK / s / run / "train"); rec = json.loads((W / "outputs" / s / "traj" / run / "solve_record.json").read_text()); T0 = np.array(rec["placement"]["T_fit"])
            raw = EP.read_tum([q for q in W.glob("outputs/**/CameraTrajectory.txt") if EP.PR.sha256_file(q) == rec["external_trajectory_sha256"]][0]); m = EP.at_frames(*raw, tt)[1]; f = int(np.flatnonzero(m)[0]); ways, out = {}, {}
            for c in ROWS:
                n = cell(c, s, k); d = [q for q in (n, n.rsplit("_k", 1)[0]) if (PK / s / q / "train/X.npz").exists()][0]; X = G if c == "clean" else np.load(PK / s / d / "train/X.npz", allow_pickle=False)["X"].astype(float)
                if c[:3] in ("yaw", "dtr"): assert n in laws, n
                law, again = laws.get(n, (NONE, False)); alls = np.array(EP.place(X, tt, *raw)[1]["T_fit"]) @ np.linalg.inv(T0); T = X[f] @ np.linalg.inv(P[f]) if again else OP.weighted(P[m], X[m], law, alls)[0]
                old = OLD["%s k%d" % (name, k)].get(c + " | weighted"); out[c] = {"rms": rms(T @ P, G)}
                if old: assert np.abs(np.array(old["poses"]) - AS.errors(T @ P, G)).max() < 0.02, (c, old["poses"], AS.errors(T @ P, G)); out[c]["psnr"] = old["psnr"]
                else: ways[c] = T
                if (s, k, c) == ("fr1", 6, "rot5"): keep = T
            for c, v in PS.score(W / "outputs" / s / "runs" / run, PK, W / "outputs/final_v23/expoP", ways).items(): out[c]["psnr"] = v["psnr"]
            res["%s k%d" % (name, k)] = out; print(name, k, "tracked %d of %d" % (m.sum(), len(m)), " ".join("%s %.2f (%.1f %.2f)" % (c, v["psnr"], *v["rms"]) for c, v in out.items()), flush=True)
    Path(sys.argv[2]).write_text(json.dumps({"what": __doc__, "rows": res}, indent=1)); example(keep, res["desk k6"]["rot5"]["psnr"])
def example(T, want):
    import torch
    from PIL import Image
    from robust3dgs.methods.model import linear_to_srgb, srgb_to_linear
    from robust3dgs.v2.score import load_pipeline
    from robust3dgs.v3 import package as PKG, score_v3 as SC
    from robust3dgs.wp2 import evaluate as E, protocol as PR
    PR.register_method_env(); D = Path(sys.argv[3]); D.mkdir(parents=True, exist_ok=True); s, base = "fr1", cell("rot5", "fr1", 6); every, imgs, index = {}, {}, []
    for c, run, A in (("frozen", base + "_frozen", None), ("nf", base + "_nf", None), ("ext", "fr1_clean_k6_ext", T), ("b6", M["rot5|b6|fr1|6"]["run"], None)):
        rd = W / "outputs" / s / "runs" / run; dv = SC.verify_delivery(rd); assert dv["pass"]; doc, z = SC.score_pkg(PK, s, dv["meta"]["n_cell"]); N, sc = PKG.load_norm_cell(dv["pkg"] / "norm_cell.json"); names = [str(x) for x in z["names_val"]]
        pv = json.loads((W / "outputs/final_v23/expoP" / (run + ".json")).read_text())["per_view"]; V = np.asarray(z["G_val"], float); V = V if A is None else np.linalg.inv(A) @ V; _, pl, _ = load_pipeline(E.find_config(rd), rd / "slim.ckpt", "val")
        for i, n in enumerate(names):
            cam = SC.make_cameras(SC.scene_query(V[i:i + 1], N, sc), doc["intrinsics"]).to("cuda")
            with torch.no_grad(): rgb = linear_to_srgb(srgb_to_linear(pl.model.get_outputs_for_camera(camera=cam)["rgb"]) * math.exp(pv[n]["gain_P"])).clamp(0, 1).cpu().numpy()
            gt = np.array(Image.open(Path(doc["frames_dir"]) / n))[..., :3]; imgs[c, n], imgs["image", n] = (rgb * 255).round().astype("uint8"), gt; every.setdefault(c, {})[n] = -10 * math.log10(float(((rgb - gt / 255.0) ** 2).mean()))
        mean, stored = np.mean(list(every[c].values())), want if c == "ext" else M["rot5|%s|fr1|6" % c]["psnr"]; print(c, run, "mean %.3f stored %.3f" % (mean, stored)); assert abs(mean - stored) < 0.03; del pl; torch.cuda.empty_cache()
    md = {c: np.median(list(v.values())) for c, v in every.items()}; rank = sorted((sum(abs(every[c][n] - md[c]) for c in every), n) for n in names); print("medians", md, "closest views", [(round(a, 2), n, {c: round(every[c][n], 1) for c in every}) for a, n in rank[:4]]); view = rank[0][1]
    for c in list(every) + ["image"]:
        f = "fr1_rot5_%s.png" % c; Image.fromarray(imgs[c, view]).save(D / f); index.append({"scene": s, "cid": "rot5", "k": 6, "view": view, "config": c, "file": f, "psnr": every[c][view] if c in every else None})
    (D / "index.json").write_text(json.dumps(index, indent=1))
if __name__ == "__main__": main()
