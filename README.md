# Swynex Technologies — Task 1
## Digital Controller (Simulated): Specify Logic

### 1. Objective

Specify and validate the logic of a fictional digital controller using the
supplied practice dataset. Deliver the complete truth table, clock/reset
assumptions, original-to-output workflow, and evidence for a normal, missing-input
and constraint-violation case. Verilog RTL and a self-checking SystemVerilog
testbench are supplemental deliverables.

### 2. Inputs and specification

The supplied practice data contains 16 records and six fields. Every combination
of four binary inputs appears exactly once. The original CSV files are unchanged;
the separate working copy is byte-identical to the original practice data.

| Field | Meaning | Accepted values |
|---|---|---|
| case_id | Synthetic case identifier | Text, T01–T16 for supplied rows |
| reset | Reset control | 0 or 1 |
| enable | Enable control | 0 or 1 |
| input_a | First logic input | 0 or 1 |
| input_b | Second logic input | 0 or 1 |
| expected_output | Supplied expected binary output | 0 or 1 for valid source rows |

The sole high output occurs in source case T08 (reset=0, enable=1, A=1, B=1).
Thus the Boolean function is:

    Y_next = (~reset) & enable & input_a & input_b

Equivalent ordered rules:

1. If reset = 1, the next output is 0, regardless of other inputs.
2. Otherwise, if enable = 0, the next output is 0.
3. Otherwise, the next output equals input_a AND input_b.

The disabled output is cleared, not held. A logic high occurs only when both
data inputs and enable are high while reset is inactive.

### 3. Truth table

| case_id | reset | enable | input_a | input_b | expected_output |
|---|---:|---:|---:|---:|---:|
| T01 | 0 | 0 | 0 | 0 | 0 |
| T02 | 0 | 0 | 0 | 1 | 0 |
| T03 | 0 | 0 | 1 | 0 | 0 |
| T04 | 0 | 0 | 1 | 1 | 0 |
| T05 | 0 | 1 | 0 | 0 | 0 |
| T06 | 0 | 1 | 0 | 1 | 0 |
| T07 | 0 | 1 | 1 | 0 | 0 |
| T08 | 0 | 1 | 1 | 1 | 1 |
| T09 | 1 | 0 | 0 | 0 | 0 |
| T10 | 1 | 0 | 0 | 1 | 0 |
| T11 | 1 | 0 | 1 | 0 | 0 |
| T12 | 1 | 0 | 1 | 1 | 0 |
| T13 | 1 | 1 | 0 | 0 | 0 |
| T14 | 1 | 1 | 0 | 1 | 0 |
| T15 | 1 | 1 | 1 | 0 | 0 |
| T16 | 1 | 1 | 1 | 1 | 0 |

The machine-readable truth table is output/truth_table.csv, using the original
field names and case IDs.

### 4. Clock/reset assumptions and design decisions

The data dictionary does not define a clock frequency, reset synchronization,
signal setup/hold timing or output latency. The following are explicit proposed
assumptions, not claims about the original assignment.

| Parameter | Assumption |
|---|---|
| Implementation | Registered, single-bit output |
| Clock | 100 MHz (10 ns period; 50% duty cycle in testbench) |
| Sampling | Rising clock edge |
| Reset | Active-high, synchronous, highest priority |
| Output after reset | 0 after a rising edge with reset asserted |
| Enable behavior | With enable low, output clears at the next rising edge |
| Output timing | Updates after the sampling edge; holds between rising edges |
| Valid signal values | Binary 0 or 1 |
| Initial state | Undefined until a valid rising edge; reset on first edge in testbench |

The truth table represents expected output **after** the rising sampling edge in
the registered design, rather than an instantaneous combinational output.
Changing reset between rising edges does not immediately clear the register.
Inputs are assumed stable around the sampling edge; real hardware setup/hold
requirements and metastability are outside this simulated task.

### 5. Validation: expected versus observed

A Python 3.12.16 execution checked every source row using an independent Boolean
model and the provided expected values. All 16 matched. The required template
has three test IDs that are distinct from source case identifiers.

| Template ID | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal: source T08 | Output 1 | Output 1 | PASS |
| T02 | Synthetic: SYN_MISSING | Reject missing input_a | Missing input: input_a | PASS |
| T03 | Synthetic: SYN_RANGE | Reject input_a=2 | Constraint violation: input_a='2'; expected 0 or 1 | PASS |

Blank and out-of-range inputs are rejected, never coerced or filled in. The
synthetic rows have an empty expected_output because a rejected input has no
valid binary controller output. Expected rejection messages are recorded in
the completed validation CSV. Those cases are CSV/data checks, not RTL
vectors, because a one-bit HDL port cannot represent a blank or the integer 2.

Actual execution evidence:
- evidence/python_validation.log: all 16 comparisons and both synthetic checks.
- output/all_case_results.csv: per-source expected, observed and PASS/FAIL values.
- output/validation-completed.csv: completed required template with evidence paths.
- evidence/original_input_sha256.txt: checksums of the three original CSV files.

The normal validation case overlaps source T08: there are 18 unique executed
Python cases (16 supplied plus two synthetic), not 19.

### 6. Supplemental RTL verification

rtl/digital_controller.v implements the specified registered logic.
tests/tb_digital_controller.sv reads vectors produced from the source CSV and
compares each DUT output against the source expected_output, using four-state
comparison and sampling after the nonblocking assignment.

The bench is designed to check all 16 source cases and seven separately labeled
synthetic timing checks for reset priority, synchronous reset assertion/release,
and enable clearing. It also has a simulation timeout and a failing exit for
mismatches or invalid/missing vectors. The intended waveform is VCD.

**RTL simulation status: NOT RUN.** Icarus Verilog (iverilog and vvp) was not
available in the execution environment. The attempted run and nonzero exit code
are recorded in evidence/rtl_simulation.log. No RTL PASS count, waveform, or
hardware coverage result is claimed. The bench and RTL have not been compiled
or simulator-tested here. Python validation is genuine and is sufficient to
demonstrate the assignment's data/logic checks, but is not a substitute for HDL
simulation.

### 7. Original-to-output workflow

    inputs/practice-data.csv, inputs/data-dictionary.csv
          |
          v
    work/practice-data-working.csv (separate byte-identical working copy)
          |
          v
    scripts/validate.py (schema, binary constraints, unique combinations,
                         Boolean equation and expected-output comparison)
          |
          +--> output/truth_table.csv
          +--> output/all_case_results.csv
          +--> output/rtl_vectors.txt
          |
    inputs/validation-template.csv + tests/synthetic-inputs.csv
          |
          v
    output/validation-completed.csv + evidence/python_validation.log
          |
          v
    Optional RTL simulation with generated vectors and self-checking bench

### 8. Reproduction

Extract this ZIP and open a terminal in the Swynex_Task1 directory. Python 3
is required; the validation script uses only the standard library. Run:

    python3 scripts/validate.py

To recreate the included log on Linux/macOS (Bash):

    set -o pipefail
    python3 scripts/validate.py | tee evidence/python_validation.log

To verify the original input hashes:

    (cd inputs && sha256sum -c ../evidence/original_input_sha256.txt)

If Icarus Verilog with SystemVerilog support is installed:

    bash scripts/run_rtl.sh

Or, from the project root, manually compile and run:

    iverilog -g2012 -s tb_digital_controller -o output/digital_controller.vvp rtl/digital_controller.v tests/tb_digital_controller.sv
    vvp output/digital_controller.vvp

The script reruns Python first, then compiles and simulates the RTL. A successful
RTL run will generate evidence/digital_controller.vcd and the simulation log.
Open the VCD in a waveform viewer, if desired. Do not mark RTL simulation as
passed until that execution actually succeeds. Re-running the script regenerates
the logs, results and vectors, without modifying any original input.

### 9. Deliverable map and limitations

| Location | Contents |
|---|---|
| inputs/ | Three untouched supplied CSV files |
| work/ | Separate original-data working copy |
| output/ | Truth table, all-case results, completed validation template, RTL vectors |
| rtl/ | Digital controller Verilog |
| tests/ | Self-checking SystemVerilog bench; clearly labeled synthetic CSV cases |
| scripts/ | Reproducible validation and simulation scripts |
| evidence/ | Genuine execution logs and source-file hashes |

This is a virtual practice task, not a real-client or production design.
The data is synthetic; no personal information, credentials, or account access
is included in the submission. No real hardware measurements, synthesis,
formal verification, timing closure or CDC verification were performed.
