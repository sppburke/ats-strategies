#!/usr/bin/env bash
# i2_test.sh: scenarios for the R123 I2 pin and seed blocks (extracted from install_1216.sh into i2_blocks.sh)
TS=$(dirname "$0"); G=86c158b4-3d68-4999-ad23-4f13cb25cee2; BUILD=v32
sc() { local name=$1; shift; I=$(mktemp -d); export I BUILD; printf '%-58s ' "$name"; ( source $TS/i2_blocks.sh; "$@" ) 2>&1 | tail -1 | cut -c1-110; rm -rf $I; }
out() { printf '%s\n' "$@" > $I/10_eval_base_output_verified.txt; }
sc "fresh: pin A1 (seed role) then seed from its one line" bash -c 'source $0/i2_blocks.sh; pin seed A1; printf "FastPass50K v32, module '$G', Calculate=OnBarClose\n" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv' $TS
sc "A1 pinned, never seeded; rerun A2 (seed role)" bash -c 'source $0/i2_blocks.sh; pin seed A1; pin seed A2' $TS
sc "no seed yet; extreme queue (no seed role)" bash -c 'source $0/i2_blocks.sh; pin "" E1' $TS
sc "seed present; extreme queue needs no pin" bash -c 'source $0/i2_blocks.sh; echo '$G' > $I/10_loaded_mvid.txt; pin "" E1; echo "proceeds"' $TS
sc "pinned A1, seeding from attempt A2" bash -c 'source $0/i2_blocks.sh; pin seed A1; printf "FastPass50K v32, module '$G', Calculate=OnBarClose\n" > $I/10_eval_base_output_verified.txt; seed A2 $I/10_eval_base.csv' $TS
sc "pinned A1, two build lines in its Output" bash -c 'source $0/i2_blocks.sh; pin seed A1; printf "FastPass50K v32, module '$G', Calculate=OnBarClose\nFastPass50K v32, module '$G', Calculate=OnBarClose\n" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv' $TS
sc "pinned A1, build line names v31" bash -c 'source $0/i2_blocks.sh; pin seed A1; printf "FastPass50K v31, module '$G', Calculate=OnBarClose\n" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv' $TS
