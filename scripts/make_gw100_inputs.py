"""RI-RS G0W0@PBE inputs for all 100 GW100 molecules (van Setten et al., JCTC 11, 5665 (2015)).

Geometries and box sizes: the GW100 inputs of project 53 (054_GW100_QZVP_grid_screening/calculations/*/tensor).
Basis aug-DZVP-MOLOPT-GTH-qN-tier-2 with GTH-PBE-qN (smallest N of the basis file), RI-RS grid optimisation, every
GW parameter at the default of the current CP2K master except NUM_TIME_FREQ_POINTS. RI basis: AUTO_RI ("auto") or the
RI_aug-DZVP-MOLOPT-GTH-qN-tier-2 set with the smallest fit error of BASIS_RI_AUG_MOLOPT_GTH ("explicit").
SCF converged to 1e-7 with Broyden mixing.

usage: python3 make_gw100_inputs.py <054 calculations folder> <data folder> <auto|explicit> <output folder>
                                    <n_freq> [<n_freq> ...]
"""
import os
import re
import sys

TEMPLATE = """&GLOBAL
  PROJECT gw
  RUN_TYPE ENERGY
  PRINT_LEVEL MEDIUM
&END GLOBAL
&FORCE_EVAL
  METHOD QS
  &DFT
    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH
{ri_file}    POTENTIAL_FILE_NAME GTH_POTENTIALS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      METHOD GPW
      EPS_DEFAULT 1.0E-14
    &END QS
    &SCF
      SCF_GUESS ATOMIC
      MAX_SCF 300
      EPS_SCF 1.0E-7
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
    &POISSON
      PERIODIC NONE
      POISSON_SOLVER MULTIPOLE
    &END POISSON
    &RI_RS
      &GRID_OPTIMIZATION
      &END GRID_OPTIMIZATION
{auto_ri}    &END RI_RS
  &END DFT
  &PROPERTIES
    &BANDSTRUCTURE
      &GW
        NUM_TIME_FREQ_POINTS {n_freq}
      &END GW
    &END BANDSTRUCTURE
  &END PROPERTIES
  &SUBSYS
    &CELL
      ABC {abc}
      PERIODIC NONE
    &END CELL
    &COORD
{coord}
    &END COORD
{kinds}
    &TOPOLOGY
      &CENTER_COORDINATES
      &END CENTER_COORDINATES
    &END TOPOLOGY
  &END SUBSYS
&END FORCE_EVAL
"""


def smallest_q_basis(basis_file):
    """element -> (basis name, valence) for aug-DZVP-MOLOPT-GTH-qN-tier-2 with the smallest N."""
    best = {}
    for line in open(basis_file):
        f = line.split()
        if len(f) < 2:
            continue
        m = re.fullmatch(r"aug-DZVP-MOLOPT-GTH-q(\d+)-tier-2", f[1])
        if m and (f[0] not in best or int(m.group(1)) < best[f[0]][1]):
            best[f[0]] = (f[1], int(m.group(1)))
    return best


def most_accurate_ri_basis(ri_file, element, ao_name):
    """RI basis of element fitted to ao_name with the smallest fit error (name ends with _error_<x>).
    The element must be checked: ao_name (e.g. aug-DZVP-MOLOPT-GTH-q5-tier-2) is shared by N, P, As, ..."""
    best = None
    for line in open(ri_file):
        f = line.split()
        if len(f) > 1 and f[0] == element and f[1].startswith("RI_" + ao_name + "_"):
            err = float(f[1].rsplit("_error_", 1)[1])
            if best is None or err < best[1]:
                best = (f[1], err)
    return best[0]


def main():
    calc, data, ri_mode, out = sys.argv[1:5]
    n_freqs = [int(x) for x in sys.argv[5:]]
    basis = smallest_q_basis(os.path.join(data, "BASIS_AUG_MOLOPT_GTH"))
    explicit = ri_mode == "explicit"
    ri_file = "    BASIS_SET_FILE_NAME BASIS_RI_AUG_MOLOPT_GTH\n" if explicit else ""
    auto_ri = "" if explicit else "      &AUTO_RI\n      &END AUTO_RI\n"
    for mol in sorted(os.listdir(calc)):
        txt = open(os.path.join(calc, mol, "tensor", "input.inp")).read()
        abc = re.search(r"^\s*ABC\s+(.+)$", txt, re.M).group(1).strip()
        coord = re.search(r"&COORD\n(.*?)\n\s*&END COORD", txt, re.S).group(1)
        lines = [ln.split() for ln in coord.splitlines() if ln.strip()]
        elements = sorted({ln[0] for ln in lines})
        kinds = []
        for e in elements:
            ri = (f"      BASIS_SET RI_AUX "
                  f"{most_accurate_ri_basis(os.path.join(data, 'BASIS_RI_AUG_MOLOPT_GTH'), e, basis[e][0])}\n"
                  if explicit else "")
            kinds.append(f"    &KIND {e}\n      BASIS_SET ORB {basis[e][0]}\n{ri}      POTENTIAL GTH-PBE-q{basis[e][1]}\n"
                         f"    &END KIND")
        kinds = "\n".join(kinds)
        coord = "\n".join("      " + " ".join(ln) for ln in lines)
        for n_freq in n_freqs:
            d = os.path.join(out, f"f{n_freq}", mol)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "input.inp"), "w") as fh:
                fh.write(TEMPLATE.format(n_freq=n_freq, abc=abc, coord=coord, kinds=kinds, ri_file=ri_file,
                                         auto_ri=auto_ri))
    print(len(os.listdir(calc)), "molecules")


if __name__ == "__main__":
    main()
