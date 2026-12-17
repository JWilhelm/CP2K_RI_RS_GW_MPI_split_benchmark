#!/bin/bash
# Crystals of the Varrassi database (bench_cryst, list $LIST), RI-RS G0W0@PBE with k-points, one after the other on one
# whole node, with binary runtime_$BIN in the MPI x OpenMP split $SPLIT (e.g. 16x8). Finished runs are skipped.
#SBATCH -N 1 --exclusive --no-requeue
module --force purge; module load DefaultModules; module load toolchain; module load foss/2025b
R=${R:-$PWD}   # folder with the inputs, the binaries runtime_<BIN>/ and the run folders
export CP2K_DATA_DIR=$R/cp2k/data OMP_PLACES=cores OMP_PROC_BIND=close OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
n=${SPLIT%x*}; t=${SPLIT#*x}; export OMP_NUM_THREADS=$t
for m in $(cat $R/$LIST); do
 d=$R/runs_cryst/${BIN}_$SPLIT/$m
 grep -q "PROGRAM ENDED" $d/out.out 2>/dev/null && continue
 mkdir -p $d; cp $R/bench_cryst/$m/input.inp $d/; cd $d
 start=$(date +%s)
 LD_LIBRARY_PATH=$R/runtime_$BIN:$LD_LIBRARY_PATH srun -n $n -c $t --cpu-bind=cores $R/runtime_$BIN/cp2k.psmp \
   -i input.inp -o out.out > run.log 2>&1 < /dev/null
 echo "$m $(( $(date +%s) - start )) s $(grep 'G0W0 indirect band gap' out.out | tail -1)"
 rm -f *.wfn* *.cube *.kp
done
