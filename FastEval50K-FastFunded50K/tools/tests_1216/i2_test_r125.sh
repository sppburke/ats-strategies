#!/usr/bin/env bash
# i2_test_r125.sh: scenarios for the seed blocks of install_1216.sh after R125 I2 (i2_blocks_r125.sh: validate, pin, seed, extracted
# verbatim by line range). run_queue's order: validate (before anything of the attempt is written) -> pin -> ... runner ... -> seed.
# The seven R123 scenarios again, then R125's: an existing invalid seed stops before anything is written; the pinned attempt's
# verified Output is kept under its own name; the seed is written whole.
TS=$(dirname "$0"); G=86c158b4-3d68-4999-ad23-4f13cb25cee2; BUILD=v33
L="FastPass50K v33, module $G, Calculate=OnBarClose"
sc() { local name=$1; shift; I=$(mktemp -d); export I BUILD G L; printf '%-66s ' "$name"; ( bash -c "source $TS/i2_blocks_r125.sh; $*" ) 2>&1 | tail -1 | cut -c1-120; rm -rf $I; }
sc "fresh: pin A1 (seed role) then seed from its one line" 'validate A1; pin seed A1; printf "%s\n" "$L" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv'
sc "A1 pinned, never seeded; rerun A2 (seed role)" 'validate A1; pin seed A1; validate A2; pin seed A2'
sc "no seed yet; extreme queue (no seed role)" 'validate E1; pin "" E1'
sc "seed present; extreme queue needs no pin" 'echo $G > $I/10_loaded_mvid.txt; validate E1; pin "" E1; echo proceeds'
sc "pinned A1, seeding from attempt A2" 'validate A1; pin seed A1; printf "%s\n" "$L" > $I/10_eval_base_output_verified.txt; seed A2 $I/10_eval_base.csv'
sc "pinned A1, two build lines in its Output" 'validate A1; pin seed A1; printf "%s\n%s\n" "$L" "$L" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv'
sc "pinned A1, build line names v31" 'validate A1; pin seed A1; printf "%s\n" "FastPass50K v31, module $G, Calculate=OnBarClose" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv'
sc "R125: empty seed file (interrupted write); baseline rerun A2" ': > $I/10_loaded_mvid.txt; echo A1 > $I/10_seed_attempt.txt; validate A2; echo "launched (wrong)"'
sc "R125: empty seed file; extreme queue E1" ': > $I/10_loaded_mvid.txt; validate E1; echo "launched (wrong)"'
sc "R125: partial id in the seed file" 'printf "86c158b4-3d68\n" > $I/10_loaded_mvid.txt; validate E1; echo "launched (wrong)"'
sc "R125: id plus a second line" 'printf "%s\nx\n" $G > $I/10_loaded_mvid.txt; validate E1; echo "launched (wrong)"'
sc "R125: id without its line break" 'printf "%s" $G > $I/10_loaded_mvid.txt; validate E1; echo "launched (wrong)"'
sc "R125: upper-case id" 'printf "%s\n" ${G^^} > $I/10_loaded_mvid.txt; validate E1; echo "launched (wrong)"'
sc "R125: valid seed; extreme queue validates and proceeds" 'printf "%s\n" $G > $I/10_loaded_mvid.txt; validate E1; pin "" E1; echo proceeds'
sc "R125: seeding keeps A1's Output; a later attempt's Output cannot replace it" 'validate A1; pin seed A1; printf "%s\n" "$L" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv >/dev/null; printf "other\n" > $I/10_eval_base_output_verified.txt; validate A2; seed A2 $I/10_eval_base.csv >/dev/null; cmp -s $I/10_seed_output_verified.txt <(printf "%s\n" "$L") && echo "kept: A1 Output preserved, seed $(cat $I/10_loaded_mvid.txt)"'
sc "R125: seed written whole, no partial file left" 'validate A1; pin seed A1; printf "%s\n" "$L" > $I/10_eval_base_output_verified.txt; seed A1 $I/10_eval_base.csv >/dev/null; ls $I | tr "\n" " "'
