#!/usr/bin/env bash
# Execute from any directory. Requires Icarus Verilog (iverilog and vvp).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p evidence output
python3 scripts/validate.py | tee evidence/python_validation.log
{
    echo 'RTL simulation tool check'
    if ! command -v iverilog || ! command -v vvp; then
        echo 'NOT RUN: Icarus Verilog (iverilog/vvp) is not available on PATH.'
        exit 2
    fi
    iverilog -V
    echo 'Compile and simulate:'
    iverilog -g2012 -s tb_digital_controller -o output/digital_controller.vvp rtl/digital_controller.v tests/tb_digital_controller.sv
    vvp output/digital_controller.vvp
} 2>&1 | tee evidence/rtl_simulation.log
