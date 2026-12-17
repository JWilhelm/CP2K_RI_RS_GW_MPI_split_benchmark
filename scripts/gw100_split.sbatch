#!/bin/bash
# GW100 RI-RS G0W0@PBE, all 100 molecules, NUM_TIME_FREQ_POINTS 10 and 30, one after the other on one whole node,
# (folder $BENCH, default bench_gw100; runs in runs_<same suffix>) with binary runtime_$BIN in the MPI x OpenMP split $SPLIT (e.g. 16x8). Finished runs (PROGRAM ENDED) are skipped.
#SBATCH -N 1 --exclusive --no-requeue
module --force purge; module load DefaultModules; module load toolchain; module load foss/2025b
R=${R:-$PWD}   # folder with the inputs, the binaries runtime_<BIN>/ and the run folders
export CP2K_DATA_DIR=$R/cp2k/data OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
B=${BENCH:-bench_gw100}; RUNS=${B/bench/runs}
n=${SPLIT%x*}; t=${SPLIT#*x}; export OMP_NUM_THREADS=$t
for f in 10 30; do
 for m in $(ls $R/$B/f$f); do
  d=$R/$RUNS/${BIN}_$SPLIT/f$f/$m
  grep -q "PROGRAM ENDED" $d/out.out 2>/dev/null && continue
  mkdir -p $d; cp $R/$B/f$f/$m/input.inp $d/; cd $d
  start=$(date +%s)
  LD_LIBRARY_PATH=$R/runtime_$BIN:$LD_LIBRARY_PATH srun -n $n -c $t --cpu-bind=cores $R/runtime_$BIN/cp2k.psmp \
    -i input.inp -o out.out > run.log 2>&1 < /dev/null
  echo "f$f $m $(( $(date +%s) - start )) s $(grep 'G0W0 HOMO-LUMO gap' out.out | tail -1)"
  rm -f *.wfn* *.cube
 done
done
