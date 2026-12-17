"""G0W0 gaps of the current master (runtime_dump) and of the fix (runtime_fix) in the MPI x OpenMP splits 16x8 and
8x16, for all systems of one benchmark folder (runs_gw100/<bin>_<split>/f<n>/<mol> or runs_cryst/<bin>_<split>/<mat>).

For every run: G0W0 gap, the levels that carry the G0W0 HOMO/VBM and LUMO/CBM (largest occupied, smallest empty
G0W0 energy over all levels, k-points and spins of the table in bandstructure_SCF_and_G0W0) and whether they are marked * or m, whether the
warning on marked band edges (separate pull request; contained in runtime_fix5) was printed, and the number of
RI functions AUTO_RI selected (NA with an explicit RI basis).

A system counts as wrong when its gap differs by more than 10 meV between the two splits although neither run marks
the level of the VBM or the CBM as not reliable (*) or multi-solution (m) in its table of G0W0 levels.

usage: python3 compare_splits.py <runs folder> [<subfolder, e.g. f10>]  > table.tsv
"""
import os
import re
import sys

ROW = re.compile(r"^\s*(\d+) \((occ|vir)\)\s+(\d+)((?:\s+-?\d+\.\d+){5})\s*([*m ]*)$")
GAP = re.compile(r"G0W0 (?:HOMO-LUMO gap|indirect band gap) \(eV\):\s+(-?\d+\.\d+)")
N_AUTO_RI = re.compile(r"AUTO_RI\| Number of automatic RI functions for .*?(\d+)\s*$", re.M)
EDGE_WARNING = "post_scf_bandstructure_utils.F:4103"
SPLITS = ("16x8", "8x16")
BINS = tuple(os.environ.get("BINS", "dump fix5").split())
THRESHOLD = 0.010


def parse(out_file):
    """gap, VBM mark, CBM mark, edge warning, number of AUTO_RI functions; None if the run did not end."""
    if not os.path.exists(out_file):
        return None
    txt = open(out_file, errors="replace").read()
    if "PROGRAM ENDED" not in txt:
        return None
    gaps = GAP.findall(txt)
    if not gaps:
        return None
    vbm, cbm = (-1e9, ""), (1e9, "")
    table = os.path.join(os.path.dirname(out_file), "bandstructure_SCF_and_G0W0")
    for line in open(table, errors="replace").read().splitlines():
        m = ROW.match(line)
        if not m:
            continue
        e_gw = float(m.group(4).split()[-1])
        mark = m.group(5).strip()
        if m.group(2) == "occ" and e_gw > vbm[0]:
            vbm = (e_gw, mark)
        if m.group(2) == "vir" and e_gw < cbm[0]:
            cbm = (e_gw, mark)
    n_ri = N_AUTO_RI.findall(txt)
    return float(gaps[-1]), vbm[1], cbm[1], EDGE_WARNING in txt, n_ri[-1] if n_ri else "NA"


def main():
    root = sys.argv[1]
    sub = sys.argv[2] if len(sys.argv) > 2 else ""
    systems = sorted(os.listdir(os.path.join(root, f"dump_{SPLITS[0]}", sub)))
    cols = [f"{b}_{s}" for b in BINS for s in SPLITS]
    print("system\t" + "\t".join(f"gap_{c}\tedge_marks_{c}\twarn_{c}\tn_auto_ri_{c}" for c in cols)
          + "\tspread_master\tspread_fix\tmaster_wrong\tfix_wrong")
    count = {"systems": 0, "complete": 0, "master_wrong": 0, "fix_wrong": 0, "fix_warned": 0,
             "master_marked_edges": 0, "master_auto_ri_differs": 0,
             "master_wrong_same_auto_ri": 0, "fix_wrong_same_auto_ri": 0}
    for name in systems:
        count["systems"] += 1
        res = {c: parse(os.path.join(root, c, sub, name, "out.out")) for c in cols}
        fields = []
        for c in cols:
            r = res[c]
            fields += ["NA"] * 4 if r is None else [f"{r[0]:.3f}", (r[1] or "-") + "/" + (r[2] or "-"),
                                                    str(int(r[3])), r[4]]
        verdict = []
        for b in BINS:
            r1, r2 = res[f"{b}_{SPLITS[0]}"], res[f"{b}_{SPLITS[1]}"]
            if r1 is None or r2 is None:
                verdict.append(None)
                continue
            spread = abs(r1[0] - r2[0])
            marked = bool(r1[1] or r1[2] or r2[1] or r2[2])
            verdict.append((spread, spread > THRESHOLD and not marked, r1[3] or r2[3], r1[4] != r2[4]))
        if None in verdict:
            fields += ["NA", "NA", "not_reached", "not_reached"]
        else:
            count["complete"] += 1
            count["master_wrong"] += verdict[0][1]
            count["fix_wrong"] += verdict[1][1]
            count["fix_warned"] += verdict[1][2]
            count["master_auto_ri_differs"] += verdict[0][3]
            count["master_wrong_same_auto_ri"] += verdict[0][1] and not verdict[0][3]
            count["fix_wrong_same_auto_ri"] += verdict[1][1] and not verdict[1][3]
            r1, r2 = res[f"dump_{SPLITS[0]}"], res[f"dump_{SPLITS[1]}"]
            count["master_marked_edges"] += bool(r1[1] or r1[2] or r2[1] or r2[2])
            fields += [f"{verdict[0][0]:.3f}", f"{verdict[1][0]:.3f}", str(int(verdict[0][1])), str(int(verdict[1][1]))]
        print(name + "\t" + "\t".join(fields))
    print("# " + ", ".join(f"{k} {v}" for k, v in count.items()), file=sys.stderr)


if __name__ == "__main__":
    main()
