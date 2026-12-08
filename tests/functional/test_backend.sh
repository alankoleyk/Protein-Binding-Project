#!/bin/bash
# Functional tests for the backend, written with ssshtest.
# Run from the project root:  bash tests/functional/test_backend.sh

SSSH=tests/functional/ssshtest
test -e $SSSH || wget -q -O $SSSH \
    https://raw.githubusercontent.com/ryanlayer/ssshtest/master/ssshtest
. $SSSH

# Let `python -c` find the backend modules (aa_array, run_back, ...)
export PYTHONPATH="$PWD/src/backend"

# ---- aa_array: interface energy -------------------------------------------

# A real mutation at a contact residue gives a number
run em_valid_mutation python -c \
    "import aa_array; print(aa_array.binding_strength(['Q25L']))"
assert_exit_code 0
assert_stdout

# "Mutating" a residue to itself changes nothing
run em_no_change python -c \
    "import aa_array; print(aa_array.binding_strength(['Q25Q']))"
assert_exit_code 0
assert_in_stdout "0.0"

# Garbage input is rejected with a clear message
run em_bad_format python -c \
    "import aa_array; aa_array.binding_strength(['hello'])"
assert_exit_code 1
assert_in_stderr "Bad mutation format"

# Residue 12 is not in the contact table
run em_not_contact python -c \
    "import aa_array; aa_array.binding_strength(['G12V'])"
assert_exit_code 1
assert_in_stderr "not a contact residue"

# Residue 25 is Q, not A
run em_wrong_wildtype python -c \
    "import aa_array; aa_array.binding_strength(['A25L'])"
assert_exit_code 1
assert_in_stderr "in the contact table"

# ---- run_back: full pipeline (needs the data/ files) ----------------------

run run_back_d33n python src/backend/run_back.py
assert_exit_code 0
assert_in_stdout "steric"
assert_in_stdout "em"
assert_in_stdout "features"