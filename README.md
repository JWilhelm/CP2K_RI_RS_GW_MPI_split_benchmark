# CP2K RI-RS G₀W₀: band gap with different numbers of MPI ranks and OpenMP threads

This repository holds the benchmark for two CP2K pull requests: cp2k/cp2k#7045 "RI-RS G₀W₀: band gap independent of the number of MPI ranks and OpenMP threads" (changes in `AUTO_RI`, the Nevanlinna continuation and the Padé fit) and cp2k/cp2k#7049 (a warning when a band-edge level is marked not reliable or multi-solution). It tests whether the G₀W₀@PBE band gap of the RI-RS GW code of CP2K (`PROPERTIES%BANDSTRUCTURE%GW`, RI basis from `AUTO_RI`, Nevanlinna continuation, default settings) changes when the same input is run with another number of MPI ranks and OpenMP threads. The test set is GW100, all 100 molecules; nothing was left out. Every molecule runs on one 128-core node, once with 16 MPI ranks × 8 OpenMP threads ("16x8") and once with 8 MPI ranks × 16 OpenMP threads ("8x16"), with `NUM_TIME_FREQ_POINTS` 10 and 30, and with two binaries, 400 runs each: the current CP2K master (folder name `dump`; it only prints the correlation self-energy in addition, no other change) and the pull requests (folder name `fix5`). The binary `fix5` contains both pull requests; the warning changes no number, so its gaps are those of cp2k/cp2k#7045.

## Definition of "wrong"

A molecule counts as wrong when its G₀W₀ HOMO-LUMO gap differs by more than 10 meV between the 16x8 and the 8x16 run although neither of the two runs marks the HOMO or the LUMO level as not reliable (`*`) or multi-solution (`m`) in the table of G₀W₀ levels that CP2K prints. The current CP2K master already prints this table with the marks, so the definition is the same for both binaries and does not depend on the warning.

## Summary

| `NUM_TIME_FREQ_POINTS` | molecules | wrong, current CP2K master | wrong, cp2k/cp2k#7045 | number of RI functions differs between 16x8 and 8x16, current CP2K master / cp2k/cp2k#7045 |
|---|---|---|---|---|
| 10 | 100 | 1 of 99 (H₂); Ne crashes in both runs | 0 of 100 | 4 of 99 / 0 of 100 |
| 30 | 100 | 1 of 100 (C₂H₅OH) | 0 of 100 | 7 of 100 / 0 of 100 |

- H₂ with 10 frequency points, current CP2K master: 18.366 eV with 22 `AUTO_RI` functions (16x8) against 18.336 eV with 20 functions (8x16). C₂H₅OH with 30 frequency points, current CP2K master: 11.066 eV against 11.097 eV, no mark in either run.
- With cp2k/cp2k#7045 the largest difference of the gap between 16x8 and 8x16 without a mark on the HOMO or LUMO level is 8 meV (10 frequency points) and 6 meV (30 frequency points).
- With the current CP2K master, Ne with 10 frequency points crashes in both runs: only one imaginary frequency lies below `FREQ_MAX_FIT`, and the Padé fit divides by zero. With cp2k/cp2k#7045 it runs.
- Not solved: with cp2k/cp2k#7045 and 30 frequency points, four molecules still have gaps that differ by more than 10 meV between 16x8 and 8x16: Ag₂ 6.110 / 6.238 eV (128 meV), C₂H₅OH 11.067 / 11.098 eV (31 meV), MgO 4.985 / 5.011 eV (26 meV), thymine 8.756 / 8.744 eV (12 meV). Each of them has a band-edge level marked not reliable (`*`) in at least one of the two runs, so they do not count as wrong. With 10 frequency points no molecule with a mark differs by more than 3 meV.

## Example: H₂, 10 frequency points

G₀W₀ HOMO-LUMO gap in eV, number of `AUTO_RI` functions in brackets:

| | 16 ranks × 8 threads | 8 ranks × 16 threads |
|---|---|---|
| current CP2K master | 18.366 (22) | 18.336 (20) |
| cp2k/cp2k#7045 | 18.380 (56) | 18.379 (56) |

`AUTO_RI` of the current CP2K master selected far fewer RI functions than requested for H₂, and a different number in the two runs.

## Accuracy of the new `AUTO_RI` selection against the whole RI pool

CP2K regtest `regtest-rpa-realspace-kp-forces/07` (H₂, GAPW), compared with a run that uses the whole pool of RI functions (`RI_AO_RATIO 100`, 472 functions). cp2k/cp2k#7045 is closer to the whole pool in both energies.

| | RI functions | exact exchange energy (Ha) | RPA correlation energy (Ha) |
|---|---|---|---|
| current CP2K master | 36 | -0.691207 | -0.068470 |
| cp2k/cp2k#7045 | 42 | -0.691169 | -0.068426 |
| whole pool | 472 | -0.690910 | -0.068355 |

## Warning on marked band edges (cp2k/cp2k#7049)

The band gap that CP2K prints at the end of the output gives no hint that a band-edge level is marked; the mark is only in the long table of all G₀W₀ levels. cp2k/cp2k#7049 prints this warning when the level that carries the G₀W₀ valence band maximum or conduction band minimum is marked not reliable (`*`) or multi-solution (`m`):

> The G₀W₀ valence band maximum (level 10) and the conduction band minimum (level 12) are marked not reliable or multi-solution (* or m in the table of G₀W₀ levels). The G₀W₀ band gap printed below may therefore depend on numerical noise. Check the SCF convergence and PROPERTIES%BANDSTRUCTURE%GW%NUM_TIME_FREQ_POINTS.

The outputs in this repository were made with a first version of the text ("therefore depends on numerical noise"); the code is otherwise the same. The warning is printed for a molecule exactly when the column "PR marks" of the tables below shows a mark in that run.

| `NUM_TIME_FREQ_POINTS` | warning printed (in at least one of the two runs) | molecules with a gap difference above 10 meV between 16x8 and 8x16 | of these with warning | largest gap difference without warning | largest gap difference with warning |
|---|---|---|---|---|---|
| 10 | 8 of 100 | 0 | - | 8 meV | 3 meV |
| 30 | 42 of 100 | 4 (Ag₂, C₂H₅OH, MgO, thymine) | 4 of 4 | 6 meV | 128 meV (Ag₂) |

Example Ag₂ with 30 frequency points: 6.110 eV with marks `*`/`*` (valence band maximum / conduction band minimum) in the 16x8 run, 6.238 eV with marks `*`/`-` in the 8x16 run.

The warning is printed for many more molecules (42 with 30 frequency points) than have a gap that changes by more than 10 meV (4): a marked band edge means that the gap may depend on numerical noise, not that it does. All molecules whose gap does change by more than 10 meV get the warning.

## Table of all test cases

Gaps in eV. "master" = the current CP2K master, "PR" = the binary `fix5` (cp2k/cp2k#7045 and cp2k/cp2k#7049), "RI" = number of `AUTO_RI` functions. "marks" = mark of the level of the valence band maximum / of the conduction band minimum in the 16x8 run, then " / " and the same for the 8x16 run (`*` = not reliable, `m` = multi-solution, `-` = not marked). "wrong" as defined above. The tables are made by `scripts/make_readme_table.py` from `table_gw100_f10.tsv` and `table_gw100_f30.tsv`.

### NUM_TIME_FREQ_POINTS 10

| molecule | master gap 16x8 | master gap 8x16 | master RI 16x8 / 8x16 | PR gap 16x8 | PR gap 8x16 | PR RI | master marks | PR marks | master wrong | PR wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| `01_He` | 27.171 | 27.171 | 15 / 16 | 27.170 | 27.170 | 45 | -/- / -/- | -/- / -/- | no | no |
| `02_Ne` | crashes | crashes | - | 25.000 | 25.000 | 88 | NA / NA | */* / */* | crashes | no |
| `03_Ar` | 19.573 | 19.571 | 76 / 76 | 19.573 | 19.570 | 87 | -/- / -/- | -/- / -/- | no | no |
| `04_Kr` | 16.612 | 16.612 | 76 / 76 | 16.612 | 16.612 | 87 | -/- / -/- | -/- / -/- | no | no |
| `05_Xe` | 14.397 | 14.397 | 79 / 79 | 14.395 | 14.396 | 89 | -/- / -/- | -/- / -/- | no | no |
| `06_H2` | 18.366 | 18.336 | 22 / 20 | 18.380 | 18.379 | 56 | -/- / -/- | -/- / -/- | yes | no |
| `07_Li2` | 4.521 | 4.519 | 82 / 81 | 4.498 | 4.496 | 90 | -/- / -/- | -/- / -/- | no | no |
| `08_Na2` | 4.653 | 4.653 | 108 / 108 | 4.653 | 4.653 | 108 | -/- / -/- | -/- / -/- | no | no |
| `09_Na4` | 3.366 | 3.367 | 216 / 216 | 3.366 | 3.367 | 216 | -/- / -/- | -/- / -/- | no | no |
| `100_CuCN` | 5.362 | 5.357 | 325 / 325 | 5.363 | 5.360 | 326 | -/- / -/- | -/- / -/- | no | no |
| `10_Na6` | 3.488 | 3.488 | 324 / 324 | 3.488 | 3.488 | 328 | -/- / -/- | -/- / -/- | no | no |
| `11_K2` | 3.269 | 3.269 | 180 / 180 | 3.269 | 3.269 | 180 | -/- / -/- | -/- / -/- | no | no |
| `12_Rb2` | 3.154 | 3.154 | 180 / 180 | 3.154 | 3.154 | 186 | -/- / -/- | -/- / -/- | no | no |
| `13_N2` | 17.462 | 17.462 | 174 / 174 | 17.457 | 17.457 | 182 | -/- / -/- | -/- / -/- | no | no |
| `14_P2` | 9.530 | 9.529 | 174 / 174 | 9.530 | 9.530 | 174 | -/- / -/- | -/- / -/- | no | no |
| `15_As2` | 8.787 | 8.787 | 174 / 174 | 8.788 | 8.788 | 174 | -/- / -/- | -/- / -/- | no | no |
| `16_F2` | 14.423 | 14.421 | 176 / 176 | 14.426 | 14.424 | 186 | -/- / -/- | -/- / -/- | no | no |
| `17_Cl2` | 10.008 | 10.009 | 174 / 174 | 10.007 | 10.007 | 176 | */- / */- | */- / */- | no | no |
| `18_Br2` | 8.806 | 8.806 | 174 / 174 | 8.807 | 8.806 | 176 | -/- / -/- | -/- / -/- | no | no |
| `19_I2` | 7.311 | 7.312 | 174 / 174 | 7.311 | 7.312 | 174 | -/- / -/- | -/- / -/- | no | no |
| `20_CH4` | 14.985 | 14.982 | 195 / 195 | 14.983 | 14.980 | 197 | -/- / -/- | -/- / -/- | no | no |
| `21_C2H6` | 13.343 | 13.338 | 336 / 336 | 13.343 | 13.338 | 336 | -/- / -/- | -/- / -/- | no | no |
| `22_C3H8` | 12.620 | 12.623 | 477 / 477 | 12.621 | 12.624 | 479 | -/- / -/- | -/- / -/- | no | no |
| `23_C4H10` | 12.164 | 12.166 | 618 / 618 | 12.167 | 12.169 | 636 | -/- / -/- | -/- / -/- | no | no |
| `24_C2H4` | 11.386 | 11.388 | 282 / 282 | 11.390 | 11.391 | 308 | -/- / -/- | -/- / -/- | no | no |
| `25_C2H2` | 12.247 | 12.244 | 228 / 228 | 12.252 | 12.249 | 238 | -/- / -/- | -/- / -/- | no | no |
| `26_C4` | 7.791 | 7.791 | 348 / 348 | 7.789 | 7.790 | 352 | -/- / -/- | -/- / -/- | no | no |
| `27_C3H6` | 11.567 | 11.570 | 423 / 423 | 11.562 | 11.566 | 450 | -/- / -/- | -/- / -/- | no | no |
| `28_C6H6` | 9.811 | 9.808 | 684 / 684 | 9.811 | 9.807 | 690 | -/- / -/- | -/- / -/- | no | no |
| `29_C8H8` | 8.110 | 8.110 | 912 / 912 | 8.111 | 8.111 | 920 | -/- / -/- | -/- / -/- | no | no |
| `30_C5H6` | 9.194 | 9.197 | 597 / 597 | 9.195 | 9.197 | 604 | -/- / -/- | -/- / -/- | no | no |
| `31_C2H3F` | 11.235 | 11.237 | 342 / 342 | 11.234 | 11.236 | 416 | -/- / -/- | -/- / -/- | no | no |
| `32_C2H3Cl` | 11.004 | 11.006 | 342 / 342 | 11.002 | 11.003 | 420 | -/- / -/- | -/- / -/- | no | no |
| `33_C2H3Br` | 10.010 | 10.012 | 342 / 342 | 10.011 | 10.013 | 414 | -/- / -/- | -/- / -/- | no | no |
| `34_C2H3I` | 9.775 | 9.775 | 342 / 342 | 9.776 | 9.775 | 433 | -/- / -/- | -/- / -/- | no | no |
| `35_CF4` | 16.834 | 16.838 | 438 / 438 | 16.834 | 16.837 | 487 | -/- / -/- | -/- / -/- | no | no |
| `36_CCl4` | 10.799 | 10.797 | 436 / 436 | 10.803 | 10.801 | 554 | -/- / -/- | -/- / -/- | no | no |
| `37_CBr4` | 8.688 | 8.688 | 438 / 438 | 8.688 | 8.688 | 445 | -/- / -/- | -/- / -/- | no | no |
| `38_CI4` | 6.626 | 6.627 | 436 / 436 | 6.625 | 6.627 | 436 | -/- / -/- | -/- / -/- | no | no |
| `39_SiH4` | 13.433 | 13.433 | 199 / 199 | 13.433 | 13.433 | 199 | -/- / -/- | -/- / -/- | no | no |
| `40_GeH4` | 13.188 | 13.188 | 196 / 196 | 13.188 | 13.188 | 199 | -/- / -/- | -/- / -/- | no | no |
| `41_Si2H6` | 11.326 | 11.325 | 336 / 336 | 11.326 | 11.325 | 336 | -/- / -/- | -/- / -/- | no | no |
| `42_Si5H12` | 9.091 | 9.091 | 759 / 759 | 9.091 | 9.091 | 809 | -/- / -/- | -/- / -/- | no | no |
| `43_LiH` | 6.945 | 6.950 | 49 / 49 | 6.950 | 6.949 | 74 | -/- / -/- | -/- / -/- | no | no |
| `44_KH` | 5.053 | 5.053 | 117 / 117 | 5.053 | 5.053 | 117 | -/- / -/- | -/- / -/- | no | no |
| `45_BH3` | 12.869 | 12.864 | 155 / 156 | 12.878 | 12.879 | 168 | -/- / -/- | -/- / -/- | no | no |
| `46_B2H6` | 12.655 | 12.655 | 336 / 336 | 12.657 | 12.657 | 360 | -/- / -/- | -/- / -/- | no | no |
| `47_NH3` | 11.528 | 11.526 | 168 / 168 | 11.527 | 11.525 | 168 | -/- / -/- | -/- / -/- | no | no |
| `48_HN3` | 11.506 | 11.505 | 288 / 288 | 11.506 | 11.505 | 322 | -/- / -/- | -/- / -/- | no | no |
| `49_PH3` | 11.224 | 11.223 | 168 / 168 | 11.224 | 11.223 | 168 | -/- / -/- | -/- / -/- | no | no |
| `50_AsH3` | 11.146 | 11.147 | 168 / 168 | 11.147 | 11.147 | 169 | -/- / -/- | -/- / -/- | no | no |
| `51_SH2` | 10.965 | 10.963 | 141 / 141 | 10.965 | 10.962 | 142 | -/- / -/- | -/- / -/- | no | no |
| `52_HF` | 16.708 | 16.711 | 114 / 114 | 16.707 | 16.710 | 116 | -/- / -/- | -/- / -/- | no | no |
| `53_HCl` | 13.540 | 13.539 | 114 / 114 | 13.540 | 13.539 | 114 | -/- / -/- | -/- / -/- | no | no |
| `54_LiF` | 9.730 | 9.728 | 132 / 132 | 9.731 | 9.729 | 133 | -/- / -/- | -/- / -/- | no | no |
| `55_MgF2` | 12.024 | 12.026 | 228 / 228 | 12.024 | 12.026 | 243 | -/- / -/- | -/- / -/- | no | no |
| `56_TiF4` | 13.068 | 13.071 | 502 / 502 | 13.068 | 13.071 | 510 | -/- / -/- | -/- / -/- | no | no |
| `57_AlF3` | 14.220 | 14.218 | 349 / 349 | 14.221 | 14.218 | 353 | -/- / -/- | -/- / -/- | no | no |
| `58_BF` | 11.644 | 11.644 | 174 / 174 | 11.646 | 11.646 | 177 | -/- / -/- | -/- / -/- | no | no |
| `59_SF4` | 12.223 | 12.221 | 436 / 436 | 12.224 | 12.222 | 476 | -/- / -/- | -/- / -/- | no | no |
| `60_BrK` | 7.092 | 7.092 | 177 / 177 | 7.092 | 7.092 | 177 | -/- / -/- | -/- / -/- | no | no |
| `61_GaCl` | 9.649 | 9.649 | 237 / 237 | 9.649 | 9.649 | 237 | -/- / -/- | -/- / -/- | no | no |
| `62_NaCl` | 7.824 | 7.825 | 141 / 141 | 7.824 | 7.825 | 142 | */- / */- | */- / */- | no | no |
| `63_MgCl2` | 10.415 | 10.415 | 228 / 228 | 10.414 | 10.414 | 240 | -/- / -/- | -/- / -/- | no | no |
| `64_AlI3` | 8.361 | 8.361 | 348 / 348 | 8.361 | 8.361 | 348 | -/- / -/- | -/- / -/- | no | no |
| `65_BN` | 6.973 | 6.973 | 174 / 174 | 6.973 | 6.973 | 174 | */* / */* | */* / */* | no | no |
| `66_NCH` | 14.440 | 14.439 | 201 / 201 | 14.443 | 14.442 | 206 | -/- / -/- | -/- / -/- | no | no |
| `67_PN` | 11.088 | 11.088 | 174 / 174 | 11.089 | 11.088 | 175 | -/- / -/- | -/- / -/- | no | no |
| `68_N2H4` | 10.146 | 10.153 | 282 / 282 | 10.149 | 10.156 | 318 | -/- / -/- | -/- / -/- | no | no |
| `69_H2CO` | 11.272 | 11.270 | 228 / 228 | 11.274 | 11.272 | 256 | -/- / -/- | -/- / -/- | no | no |
| `70_CH3OH` | 11.614 | 11.612 | 282 / 282 | 11.615 | 11.612 | 283 | -/- / -/- | -/- / -/- | no | no |
| `71_C2H5OH` | 11.097 | 11.103 | 423 / 423 | 11.097 | 11.103 | 436 | -/- / -/- | -/- / -/- | no | no |
| `72_C2H4O` | 10.453 | 10.444 | 369 / 369 | 10.454 | 10.446 | 445 | -/- / -/- | -/- / -/- | no | no |
| `73_C4H10O4` | 10.169 | 10.169 | 705 / 705 | 10.180 | 10.181 | 884 | -/- / -/- | -/- / -/- | no | no |
| `74_HCOOH` | 11.956 | 11.955 | 315 / 315 | 11.958 | 11.957 | 354 | -/- / -/- | -/- / -/- | no | no |
| `75_H2O2` | 12.437 | 12.441 | 228 / 228 | 12.439 | 12.443 | 242 | -/- / -/- | -/- / -/- | no | no |
| `76_H2O` | 13.640 | 13.645 | 141 / 141 | 13.638 | 13.643 | 141 | -/- / -/- | -/- / -/- | no | no |
| `77_CO2` | 15.030 | 15.031 | 261 / 261 | 15.026 | 15.026 | 280 | -/- / -/- | -/- / -/- | no | no |
| `78_CS2` | 9.511 | 9.511 | 261 / 261 | 9.511 | 9.511 | 261 | -/- / -/- | -/- / -/- | no | no |
| `79_OCS` | 12.119 | 12.120 | 262 / 262 | 12.121 | 12.122 | 297 | -/- / -/- | -/- / -/- | no | no |
| `80_OCSe` | 11.099 | 11.098 | 262 / 262 | 11.099 | 11.098 | 286 | -/- / -/- | -/- / -/- | no | no |
| `81_CO` | 14.461 | 14.463 | 174 / 174 | 14.461 | 14.463 | 174 | -/- / -/- | -/- / -/- | no | no |
| `82_O3` | 9.551 | 9.553 | 261 / 261 | 9.551 | 9.553 | 261 | */- / */- | */- / */- | no | no |
| `83_SO2` | 10.882 | 10.883 | 261 / 261 | 10.882 | 10.882 | 261 | -/- / -/- | -/- / -/- | no | no |
| `84_BeO` | 6.649 | 6.649 | 132 / 132 | 6.649 | 6.649 | 133 | */- / */- | */- / */- | no | no |
| `85_MgO` | 4.891 | 4.891 | 141 / 141 | 4.892 | 4.892 | 148 | */* / */* | */* / */* | no | no |
| `86_C7H8` | 9.369 | 9.370 | 825 / 825 | 9.369 | 9.369 | 839 | -/- / -/- | -/- / -/- | no | no |
| `87_C8H10` | 9.326 | 9.324 | 966 / 966 | 9.325 | 9.323 | 985 | -/- / -/- | -/- / -/- | no | no |
| `88_C6F6` | 9.675 | 9.675 | 1044 / 1044 | 9.675 | 9.675 | 1050 | -/- / -/- | -/- / -/- | no | no |
| `89_C6H5OH` | 9.112 | 9.106 | 771 / 771 | 9.112 | 9.106 | 773 | -/- / -/- | -/- / -/- | no | no |
| `90_C6H5NH2` | 8.491 | 8.497 | 798 / 798 | 8.491 | 8.497 | 800 | -/- / -/- | -/- / -/- | no | no |
| `91_C5H5N` | 9.537 | 9.539 | 657 / 657 | 9.545 | 9.547 | 825 | -/- / -/- | -/- / -/- | no | no |
| `92_guanine` | 8.063 | 8.059 | 1092 / 1092 | 8.058 | 8.054 | 1364 | -/- / -/- | -/- / -/- | no | no |
| `93_adenine` | 8.380 | 8.382 | 1005 / 1005 | 8.378 | 8.380 | 1272 | -/- / -/- | -/- / -/- | no | no |
| `94_cytosine` | 8.507 | 8.508 | 831 / 831 | 8.506 | 8.507 | 1028 | -/- / -/- | -/- / -/- | no | no |
| `95_thymine` | 8.741 | 8.743 | 945 / 945 | 8.739 | 8.742 | 1149 | -/- / -/- | -/- / -/- | no | no |
| `96_uracil` | 9.078 | 9.076 | 804 / 804 | 9.077 | 9.076 | 987 | -/- / -/- | -/- / -/- | no | no |
| `97_urea` | 9.942 | 9.941 | 457 / 457 | 9.942 | 9.941 | 459 | -/- / -/- | -/- / -/- | no | no |
| `98_Ag2` | 6.189 | 6.185 | 302 / 302 | 6.194 | 6.191 | 312 | */- / */- | */- / */- | no | no |
| `99_Cu2` | 3.189 | 3.190 | 300 / 300 | 3.189 | 3.189 | 300 | -/- / -/- | -/- / -/- | no | no |

### NUM_TIME_FREQ_POINTS 30

| molecule | master gap 16x8 | master gap 8x16 | master RI 16x8 / 8x16 | PR gap 16x8 | PR gap 8x16 | PR RI | master marks | PR marks | master wrong | PR wrong |
|---|---|---|---|---|---|---|---|---|---|---|
| `01_He` | 27.172 | 27.172 | 16 / 15 | 27.171 | 27.171 | 45 | -/- / -/- | -/- / -/- | no | no |
| `02_Ne` | 24.999 | 24.999 | 87 / 89 | 24.998 | 24.999 | 88 | -/- / -/- | -/- / -/- | no | no |
| `03_Ar` | 19.571 | 19.570 | 76 / 76 | 19.571 | 19.571 | 87 | -/- / -/- | -/- / -/- | no | no |
| `04_Kr` | 16.611 | 16.612 | 76 / 76 | 16.611 | 16.612 | 87 | -/- / -/- | -/- / -/- | no | no |
| `05_Xe` | 14.393 | 14.393 | 79 / 79 | 14.392 | 14.392 | 89 | -/- / -/- | -/- / -/- | no | no |
| `06_H2` | 18.333 | 18.327 | 20 / 22 | 18.379 | 18.376 | 56 | -/- / -/- | -/- / -/- | no | no |
| `07_Li2` | 4.522 | 4.520 | 82 / 82 | 4.499 | 4.497 | 90 | -/* / -/* | -/* / -/* | no | no |
| `08_Na2` | 4.655 | 4.656 | 108 / 108 | 4.655 | 4.656 | 108 | -/* / -/* | -/* / -/* | no | no |
| `09_Na4` | 3.365 | 3.365 | 216 / 216 | 3.365 | 3.365 | 216 | */* / */* | */* / */* | no | no |
| `100_CuCN` | 5.335 | 5.330 | 325 / 325 | 5.336 | 5.331 | 326 | -/- / -/- | -/- / -/- | no | no |
| `10_Na6` | 3.488 | 3.488 | 324 / 324 | 3.488 | 3.488 | 328 | */- / */* | */- / */* | no | no |
| `11_K2` | 3.266 | 3.266 | 180 / 180 | 3.266 | 3.266 | 180 | */* / */* | */* / */* | no | no |
| `12_Rb2` | 3.171 | 3.171 | 180 / 180 | 3.171 | 3.171 | 186 | */* / */* | */* / */* | no | no |
| `13_N2` | 17.459 | 17.459 | 174 / 174 | 17.454 | 17.454 | 182 | -/- / -/- | -/- / -/- | no | no |
| `14_P2` | 9.528 | 9.528 | 174 / 174 | 9.529 | 9.529 | 174 | -/- / -/- | -/- / -/- | no | no |
| `15_As2` | 8.786 | 8.786 | 174 / 174 | 8.787 | 8.787 | 174 | -/- / -/- | -/- / -/- | no | no |
| `16_F2` | 14.449 | 14.446 | 176 / 176 | 14.452 | 14.449 | 186 | */* / */* | */* / */* | no | no |
| `17_Cl2` | 10.012 | 10.012 | 174 / 174 | 10.010 | 10.011 | 176 | -/* / -/* | -/* / -/* | no | no |
| `18_Br2` | 8.808 | 8.808 | 174 / 174 | 8.808 | 8.808 | 176 | */* / */* | */* / */* | no | no |
| `19_I2` | 7.317 | 7.318 | 174 / 174 | 7.317 | 7.318 | 174 | */* / */* | */* / */* | no | no |
| `20_CH4` | 14.959 | 14.956 | 195 / 195 | 14.957 | 14.954 | 197 | -/- / -/- | -/- / -/- | no | no |
| `21_C2H6` | 13.316 | 13.311 | 336 / 336 | 13.316 | 13.311 | 336 | -/- / -/- | -/- / -/- | no | no |
| `22_C3H8` | 12.603 | 12.606 | 477 / 477 | 12.604 | 12.607 | 479 | -/- / -/- | -/- / -/- | no | no |
| `23_C4H10` | 12.162 | 12.165 | 618 / 618 | 12.165 | 12.167 | 636 | -/- / -/- | -/- / -/- | no | no |
| `24_C2H4` | 11.385 | 11.386 | 282 / 282 | 11.389 | 11.389 | 308 | -/- / -/- | -/- / -/- | no | no |
| `25_C2H2` | 12.240 | 12.237 | 228 / 228 | 12.245 | 12.241 | 238 | -/- / -/- | -/- / -/- | no | no |
| `26_C4` | 7.791 | 7.791 | 348 / 348 | 7.790 | 7.790 | 352 | */* / */* | */* / */* | no | no |
| `27_C3H6` | 11.564 | 11.567 | 423 / 423 | 11.560 | 11.564 | 450 | -/- / -/- | -/- / -/- | no | no |
| `28_C6H6` | 9.807 | 9.804 | 684 / 684 | 9.807 | 9.803 | 690 | -/- / -/- | -/- / -/- | no | no |
| `29_C8H8` | 8.109 | 8.110 | 912 / 912 | 8.110 | 8.110 | 920 | */* / */* | */* / */* | no | no |
| `30_C5H6` | 9.192 | 9.194 | 597 / 597 | 9.192 | 9.194 | 604 | -/- / -/- | -/- / -/- | no | no |
| `31_C2H3F` | 11.236 | 11.235 | 342 / 342 | 11.235 | 11.234 | 416 | -/- / -/- | -/- / -/- | no | no |
| `32_C2H3Cl` | 11.004 | 11.005 | 342 / 342 | 11.001 | 11.003 | 420 | -/* / -/- | -/- / -/- | no | no |
| `33_C2H3Br` | 10.004 | 10.006 | 342 / 342 | 10.004 | 10.006 | 414 | -/- / -/- | -/- / -/- | no | no |
| `34_C2H3I` | 9.766 | 9.766 | 342 / 342 | 9.767 | 9.766 | 433 | -/- / -/- | -/- / -/- | no | no |
| `35_CF4` | 16.828 | 16.832 | 438 / 438 | 16.826 | 16.831 | 487 | -/- / -/- | -/- / -/- | no | no |
| `36_CCl4` | 10.796 | 10.794 | 436 / 436 | 10.799 | 10.798 | 554 | -/- / -/- | -/- / -/- | no | no |
| `37_CBr4` | 8.690 | 8.690 | 438 / 438 | 8.690 | 8.690 | 445 | -/* / -/* | -/* / -/* | no | no |
| `38_CI4` | 6.612 | 6.613 | 436 / 435 | 6.612 | 6.612 | 436 | */* / */- | */* / */- | no | no |
| `39_SiH4` | 13.428 | 13.428 | 199 / 199 | 13.428 | 13.428 | 199 | -/- / -/- | -/- / -/- | no | no |
| `40_GeH4` | 13.174 | 13.174 | 196 / 196 | 13.173 | 13.173 | 199 | -/- / -/- | -/- / -/- | no | no |
| `41_Si2H6` | 11.324 | 11.323 | 336 / 336 | 11.324 | 11.323 | 336 | -/- / -/- | -/- / -/- | no | no |
| `42_Si5H12` | 9.102 | 9.102 | 759 / 759 | 9.102 | 9.102 | 809 | -/- / -/- | -/- / -/- | no | no |
| `43_LiH` | 6.931 | 6.932 | 48 / 49 | 6.940 | 6.940 | 74 | -/- / -/- | -/- / -/- | no | no |
| `44_KH` | 5.070 | 5.070 | 117 / 117 | 5.070 | 5.070 | 117 | -/* / -/* | -/* / -/* | no | no |
| `45_BH3` | 12.855 | 12.858 | 154 / 156 | 12.868 | 12.869 | 168 | -/- / -/- | -/- / -/- | no | no |
| `46_B2H6` | 12.649 | 12.650 | 336 / 336 | 12.651 | 12.651 | 360 | -/- / -/- | -/- / -/- | no | no |
| `47_NH3` | 11.523 | 11.521 | 168 / 168 | 11.522 | 11.520 | 168 | -/- / -/- | -/- / -/- | no | no |
| `48_HN3` | 11.505 | 11.505 | 288 / 288 | 11.505 | 11.505 | 322 | -/- / -/- | -/- / -/- | no | no |
| `49_PH3` | 11.222 | 11.222 | 168 / 168 | 11.222 | 11.222 | 168 | -/- / -/- | -/- / -/- | no | no |
| `50_AsH3` | 11.145 | 11.146 | 168 / 168 | 11.145 | 11.146 | 169 | -/- / -/- | -/- / -/- | no | no |
| `51_SH2` | 10.968 | 10.966 | 141 / 141 | 10.968 | 10.965 | 142 | -/- / -/- | -/- / -/- | no | no |
| `52_HF` | 16.709 | 16.711 | 114 / 114 | 16.708 | 16.710 | 116 | -/- / -/- | -/- / -/- | no | no |
| `53_HCl` | 13.541 | 13.540 | 114 / 114 | 13.541 | 13.540 | 114 | -/- / -/- | -/- / -/- | no | no |
| `54_LiF` | 9.719 | 9.717 | 132 / 132 | 9.720 | 9.718 | 133 | -/- / -/- | -/- / -/- | no | no |
| `55_MgF2` | 12.059 | 12.060 | 228 / 229 | 12.058 | 12.060 | 243 | */- / */- | */- / */- | no | no |
| `56_TiF4` | 13.043 | 13.046 | 502 / 502 | 13.043 | 13.046 | 510 | */* / */* | */* / */* | no | no |
| `57_AlF3` | 14.227 | 14.224 | 349 / 349 | 14.227 | 14.224 | 353 | */- / */- | */- / */- | no | no |
| `58_BF` | 11.641 | 11.641 | 174 / 174 | 11.643 | 11.643 | 177 | -/- / -/- | -/- / -/- | no | no |
| `59_SF4` | 12.215 | 12.209 | 436 / 436 | 12.216 | 12.209 | 476 | -/* / -/- | -/* / -/- | no | no |
| `60_BrK` | 7.011 | 7.011 | 177 / 177 | 7.011 | 7.011 | 177 | */- / */- | */- / */- | no | no |
| `61_GaCl` | 9.640 | 9.640 | 237 / 237 | 9.640 | 9.640 | 237 | -/- / -/- | -/- / -/- | no | no |
| `62_NaCl` | 7.742 | 7.744 | 141 / 141 | 7.742 | 7.744 | 142 | -/- / */- | -/- / */- | no | no |
| `63_MgCl2` | 10.447 | 10.447 | 228 / 228 | 10.447 | 10.447 | 240 | */- / */- | */- / */- | no | no |
| `64_AlI3` | 8.356 | 8.356 | 348 / 348 | 8.356 | 8.356 | 348 | -/- / -/- | -/- / -/- | no | no |
| `65_BN` | 7.175 | 7.174 | 174 / 174 | 7.175 | 7.174 | 174 | */* / */* | */* / */* | no | no |
| `66_NCH` | 14.439 | 14.438 | 201 / 201 | 14.441 | 14.440 | 206 | -/- / -/- | -/- / -/- | no | no |
| `67_PN` | 11.065 | 11.064 | 174 / 174 | 11.066 | 11.065 | 175 | -/- / -/- | -/- / -/- | no | no |
| `68_N2H4` | 10.148 | 10.155 | 282 / 282 | 10.151 | 10.158 | 318 | */- / */- | */- / */- | no | no |
| `69_H2CO` | 11.256 | 11.253 | 228 / 228 | 11.258 | 11.255 | 256 | -/- / -/- | -/- / -/- | no | no |
| `70_CH3OH` | 11.610 | 11.610 | 282 / 282 | 11.610 | 11.611 | 283 | -/- / -/- | -/- / -/- | no | no |
| `71_C2H5OH` | 11.066 | 11.097 | 423 / 423 | 11.067 | 11.098 | 436 | -/- / -/- | */- / -/- | yes | no |
| `72_C2H4O` | 10.436 | 10.431 | 369 / 369 | 10.438 | 10.431 | 445 | */* / */* | */* / */* | no | no |
| `73_C4H10O4` | 10.167 | 10.167 | 705 / 705 | 10.178 | 10.178 | 884 | -/- / -/- | -/- / -/- | no | no |
| `74_HCOOH` | 11.949 | 11.947 | 315 / 315 | 11.951 | 11.950 | 354 | -/* / -/* | -/* / -/* | no | no |
| `75_H2O2` | 12.434 | 12.437 | 228 / 228 | 12.436 | 12.439 | 242 | -/- / -/- | -/- / -/- | no | no |
| `76_H2O` | 13.639 | 13.644 | 141 / 141 | 13.637 | 13.642 | 141 | -/- / -/- | -/- / -/- | no | no |
| `77_CO2` | 15.028 | 15.029 | 261 / 261 | 15.025 | 15.025 | 280 | -/- / -/- | -/- / -/- | no | no |
| `78_CS2` | 9.519 | 9.519 | 261 / 261 | 9.519 | 9.519 | 261 | -/- / -/- | -/- / -/- | no | no |
| `79_OCS` | 12.118 | 12.119 | 262 / 262 | 12.119 | 12.121 | 297 | -/* / -/* | -/* / -/* | no | no |
| `80_OCSe` | 11.096 | 11.095 | 262 / 262 | 11.096 | 11.097 | 286 | -/- / -/- | -/- / -/- | no | no |
| `81_CO` | 14.459 | 14.457 | 174 / 174 | 14.459 | 14.457 | 174 | -/- / -/- | -/- / -/- | no | no |
| `82_O3` | 9.768 | 9.770 | 261 / 261 | 9.768 | 9.770 | 261 | */* / */* | */* / */* | no | no |
| `83_SO2` | 10.881 | 10.876 | 261 / 261 | 10.881 | 10.875 | 261 | -/- / -/- | -/- / -/- | no | no |
| `84_BeO` | 6.987 | 6.987 | 132 / 132 | 7.000 | 7.000 | 133 | *  m/* / *  m/* | *  m/* / *  m/* | no | no |
| `85_MgO` | 4.980 | 5.010 | 141 / 141 | 4.985 | 5.011 | 148 | */* / */* | */* / */* | no | no |
| `86_C7H8` | 9.366 | 9.367 | 825 / 825 | 9.365 | 9.366 | 839 | -/- / -/- | -/- / -/- | no | no |
| `87_C8H10` | 9.322 | 9.318 | 966 / 966 | 9.322 | 9.319 | 985 | -/- / -/- | -/- / -/- | no | no |
| `88_C6F6` | 9.690 | 9.690 | 1044 / 1044 | 9.690 | 9.690 | 1050 | */- / */- | */- / */- | no | no |
| `89_C6H5OH` | 9.098 | 9.092 | 771 / 771 | 9.098 | 9.092 | 773 | */- / */- | */- / -/- | no | no |
| `90_C6H5NH2` | 8.489 | 8.495 | 798 / 798 | 8.489 | 8.495 | 800 | */- / */- | */- / */- | no | no |
| `91_C5H5N` | 9.540 | 9.544 | 657 / 657 | 9.549 | 9.554 | 825 | -/- / -/- | -/- / -/- | no | no |
| `92_guanine` | 8.044 | 8.044 | 1092 / 1092 | 8.040 | 8.039 | 1364 | */* / -/* | */* / -/* | no | no |
| `93_adenine` | 8.384 | 8.386 | 1005 / 1005 | 8.382 | 8.384 | 1272 | */* / */* | */* / */* | no | no |
| `94_cytosine` | 8.503 | 8.504 | 831 / 831 | 8.502 | 8.503 | 1028 | */- / */- | */- / */- | no | no |
| `95_thymine` | 8.749 | 8.775 | 945 / 945 | 8.756 | 8.744 | 1149 | -/- / */- | -/- / */- | no | no |
| `96_uracil` | 9.079 | 9.077 | 804 / 804 | 9.078 | 9.077 | 987 | */- / */* | */- / */* | no | no |
| `97_urea` | 9.935 | 9.934 | 457 / 457 | 9.936 | 9.935 | 459 | */- / */- | */- / */- | no | no |
| `98_Ag2` | 6.118 | 6.194 | 302 / 302 | 6.110 | 6.238 | 312 | */* / */- | */* / */- | no | no |
| `99_Cu2` | 3.243 | 3.245 | 300 / 300 | 3.243 | 3.245 | 300 | */* / */* | */* / */* | no | no |

## Folder layout

- `inputs/gw100/f10/<molecule>/input.inp`, `inputs/gw100/f30/<molecule>/input.inp`: CP2K inputs of the 100 GW100 molecules with `NUM_TIME_FREQ_POINTS` 10 and 30.
- `inputs/crystals/<material>/input.inp`: CP2K inputs of the crystal benchmark (see below).
- `outputs/gw100/<binary>_<split>/f<n>/<molecule>.out.gz`: CP2K outputs; `<binary>` is `dump` (the current CP2K master) or `fix5` (cp2k/cp2k#7045 together with cp2k/cp2k#7049), `<split>` is `16x8` or `8x16`, `<n>` is 10 or 30.
- `table_gw100_f10.tsv`, `table_gw100_f30.tsv`: gap, marks of the band-edge levels, warning and number of `AUTO_RI` functions of every run.
- `scripts/`: `make_gw100_inputs.py` and `make_crystal_inputs.py` (inputs), `gw100_split.sbatch` and `cryst_split.sbatch` (job scripts), `list_cryst_a.txt` and `list_cryst_b.txt` (lists of the crystals), `compare_splits.py` (reads the outputs and writes the tsv tables), `make_readme_table.py` (writes the tables of this README).

## Crystals

The same benchmark for 100 crystals with k-points is still running and will be added.
