"""Random draw (seed 20261216) of 100 of the 308 crystals of the Varrassi database (0066, aug-SZV-MOLOPT-GTH tier 2
inputs, RI-RS G0W0@PBE with k-points, every GW parameter at its default). EPS_DEFAULT raised to 1e-16 as in the
current make_inputs.py of 0066 (1e-12 left an SCF noise floor). The 0066 inputs have &AUTO_RI and &RI_RS inside
&GW, which the current CP2K master no longer reads; they are moved to &DFT &RI_RS. Writes bench_cryst/<material>/input.inp and the two
run lists list_cryst_{a,b}.txt (alternating, largest cells first).

usage: python3 make_crystal_inputs.py <list_aug-SZ2.txt> <output folder>
"""
import os
import random
import sys

OLD_GW = """      &GW
        &AUTO_RI
        &END AUTO_RI
        &RI_RS
          &GRID_OPTIMIZATION
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END GW
"""
NEW_GW = """      &GW
      &END GW
"""
NEW_RI_RS = """    &RI_RS
      &GRID_OPTIMIZATION
      &END GRID_OPTIMIZATION
      &AUTO_RI
      &END AUTO_RI
    &END RI_RS
  &END DFT
"""

lst, out = sys.argv[1:3]
runs = [ln.split() for ln in open(lst) if ln.strip()]
draw = random.Random(20261216).sample(sorted(runs), 100)
draw.sort(key=lambda r: -int(r[1]))
for name_list in ("a", "b"):
    open(os.path.join(out, f"list_cryst_{name_list}.txt"), "w").close()
for i, (folder, natoms) in enumerate(draw):
    material = os.path.basename(os.path.dirname(folder))
    d = os.path.join(out, "bench_cryst", material)
    os.makedirs(d, exist_ok=True)
    txt = open(os.path.join(folder, "input.inp")).read()
    for old in ("EPS_DEFAULT 1.0E-12", OLD_GW, "  &END DFT\n"):
        assert txt.count(old) == 1, (material, old)
    txt = txt.replace("EPS_DEFAULT 1.0E-12", "EPS_DEFAULT 1.0E-16").replace(OLD_GW, NEW_GW)
    open(os.path.join(d, "input.inp"), "w").write(txt.replace("  &END DFT\n", NEW_RI_RS))
    with open(os.path.join(out, f"list_cryst_{'ab'[i % 2]}.txt"), "a") as fh:
        fh.write(material + "\n")
print(len(draw), "crystals")
