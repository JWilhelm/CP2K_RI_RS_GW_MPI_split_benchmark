"""Markdown tables of all GW100 molecules for the README, from table_gw100_f10.tsv and table_gw100_f30.tsv.

"wrong" = the G0W0 gap differs by more than 10 meV between the splits 16x8 and 8x16 and neither run prints the
warning on marked band edges. A molecule whose run crashed is listed as "crashes".

usage: python3 scripts/make_readme_table.py   (in the top folder of the repository)
"""
import csv
import os

TOP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
THRESHOLD_EV = 0.010


def number_of_ri_functions(n_16x8, n_8x16):
    return n_16x8 if n_16x8 == n_8x16 else f"{n_16x8} / {n_8x16}"


def wrong(row, binary):
    gaps = [row[f"gap_{binary}_{split}"] for split in ("16x8", "8x16")]
    if "NA" in gaps:
        return "crashes"
    warned = "1" in (row[f"warn_{binary}_16x8"], row[f"warn_{binary}_8x16"])
    differs = abs(float(gaps[0]) - float(gaps[1])) > THRESHOLD_EV
    return "yes" if differs and not warned else "no"


def pr_warning(row):
    warned = [split for split in ("16x8", "8x16") if row[f"warn_fix5_{split}"] == "1"]
    if len(warned) == 2:
        return "yes"
    return f"yes ({warned[0]} only)" if warned else "no"


def gap(value):
    return "crashes" if value == "NA" else value


for n_freq in (10, 30):
    print(f"### NUM_TIME_FREQ_POINTS {n_freq}\n")
    print("| molecule | master gap 16x8 | master gap 8x16 | master RI 16x8 / 8x16 | PR gap 16x8 | PR gap 8x16 | PR RI "
          "| PR warning | master wrong | PR wrong |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    with open(os.path.join(TOP, f"table_gw100_f{n_freq}.tsv")) as tsv:
        for row in csv.DictReader(tsv, delimiter="\t"):
            master_ri = "-" if row["n_auto_ri_dump_16x8"] == "NA" else \
                f"{row['n_auto_ri_dump_16x8']} / {row['n_auto_ri_dump_8x16']}"
            print(f"| `{row['system']}` | {gap(row['gap_dump_16x8'])} | {gap(row['gap_dump_8x16'])} | {master_ri} "
                  f"| {row['gap_fix5_16x8']} | {row['gap_fix5_8x16']} "
                  f"| {number_of_ri_functions(row['n_auto_ri_fix5_16x8'], row['n_auto_ri_fix5_8x16'])} "
                  f"| {pr_warning(row)} | {wrong(row, 'dump')} | {wrong(row, 'fix5')} |")
    print()
