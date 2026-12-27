"""ORB-SLAM3 in the weighted placement (rule 23.41) on the TEST views: the test counterpart of orb_levels.json and of the weighted rows of orb_placement.json (MAIN_TEXT_VERDICTS.md, section 5).
Rendering only.  The placement is computed by the unchanged code from the same inputs and never sees a test view; it must equal the one behind the validation scores (checked by its pose errors).
Check of the shortcut: the Clean map where it was trained must give the official test score of that run.
    orb_levels_test.py <bundle> <out.json>"""
import sys, json
from pathlib import Path
import orb_levels as OL
import numpy as np
OP, PS, AS, DL, W, PK, NONE = OL.OP, OL.PS, OL.AS, OL.DL, OL.W, OL.PK, OL.NONE
D = Path(__file__).resolve().parents[2] / "outputs"; VAL = json.loads((D / "diagnostics/orb_levels.json").read_text())["rows"]; OFF = json.loads((D / "final_v23/final_v23_test.json").read_text())["metrics"]
ROWS = OL.ROWS + ["mix5+yaw5", "mix5+dtr5"]
class Test(dict):                                                  # the held-out file with the test views in the place of the validation views
    files = property(lambda q: list(q))
def main():
    from robust3dgs.v4p import ext_place as EP
    from robust3dgs.v3 import score_v3 as SC
    old = SC.score_pkg
    def pkg(*q):
        doc, z = old(*q); h = Test({k: z[k] for k in z.files}); assert not set(map(str, z["names_val"])) & set(map(str, z["names_test"])); h["G_val"], h["names_val"] = z["G_test"], z["names_test"]; return doc, h
    SC.score_pkg = pkg; PS.OUT = W / "realdrift/place_test"
    laws = {r["run"]: (r["law"] or NONE, r["measured_again"]) for f in ("sixth_version_main.json", "sixth_version_lower.json") for r in json.loads((D / "diagnostics" / f).read_text())}; res = {}
    for s, name in (("fr1", "desk"), ("fr3", "office")):
        G = PS.load(s, "clean"); tt = np.asarray(np.load(PK / s / ("%s_clean" % s) / "train/X.npz", allow_pickle=False)["timestamps"], np.float64)
        for k in (4, 5, 6):
            run = "%s_clean_k%d_ext" % (s, k); P, _ = AS.trained_poses(PK / s / run / "train"); rec = json.loads((W / "outputs" / s / "traj" / run / "solve_record.json").read_text()); T0 = np.array(rec["placement"]["T_fit"])
            raw = EP.read_tum([q for q in W.glob("outputs/**/CameraTrajectory.txt") if EP.PR.sha256_file(q) == rec["external_trajectory_sha256"]][0]); m = EP.at_frames(*raw, tt)[1]; f = int(np.flatnonzero(m)[0]); ways = {"as trained": np.eye(4)}
            for c in ROWS:
                n = OL.cell(c, s, k); d = [q for q in (n, n.rsplit("_k", 1)[0]) if (PK / s / q / "train/X.npz").exists()][0]; X = G if c == "clean" else np.load(PK / s / d / "train/X.npz", allow_pickle=False)["X"].astype(float)
                if "yaw" in c or "dtr" in c: assert n in laws, n
                law, again = laws.get(n, (NONE, False)); alls = np.array(EP.place(X, tt, *raw)[1]["T_fit"]) @ np.linalg.inv(T0); ways[c] = X[f] @ np.linalg.inv(P[f]) if again else OP.weighted(P[m], X[m], law, alls)[0]
                if c in OL.ROWS: a, b = OL.rms(ways[c] @ P, G), VAL["%s k%d" % (name, k)][c]["rms"]
                else: a, b = AS.errors(ways[c] @ P, G), OL.OLD["%s k%d" % (name, k)][c + " | weighted"]["poses"]
                assert np.abs(np.array(a) - b).max() < 0.02, (run, c, a, b)
            r = PS.score(W / "outputs" / s / "runs" / run, PK, W / "outputs/final_v23/expoP_test", ways); own, off = r.pop("as trained")["psnr"], OFF["clean|ext|%s|%d" % (s, k)]["psnr"]; assert abs(own - off) < 0.03, (run, own, off)
            res["%s k%d" % (name, k)] = r; print(name, k, "as trained %.3f, official %.3f |" % (own, off), " ".join("%s %.2f" % (c, v["psnr"]) for c, v in r.items()), flush=True)
    Path(sys.argv[2]).write_text(json.dumps({"what": __doc__, "rows": res}, indent=1))
if __name__ == "__main__": main()
