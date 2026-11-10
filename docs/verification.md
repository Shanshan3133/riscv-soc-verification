# Verification

## Simulation regression

Run `python scripts/test_all.py` from the repository root. It generates the smoke image, runs CPU differential tests and SoC integration tests, and replays RTL responses through the Python client. Dependencies are Python 3.12+ and Icarus Verilog 12/13; no FPGA, RISC-V GCC, or pytest is required.

On Windows, `python scripts/setup_windows.py` installs tools under `.tools/` without changing the system PATH. Packages come from the official MSYS2 repository; versions and SHA256 values are in `scripts/windows-tools.json`. Set `IVERILOG` to the absolute compiler path for another installation. Linux uses the same entry point after Python and Icarus are installed.

The GitHub Actions workflow runs the simulation suite. The initial remote run [completed successfully](https://github.com/Shanshan3133/riscv-soc-verification/actions/runs/41865797242). Remote CI does not run Vivado or access a physical board.

## CPU differential testing

The Python model uses byte-addressed memory, while the RTL testbench models 32-bit words and byte enables. Every retired instruction is compared for PC, encoding, destination register, and writeback value; memory instructions also compare address/data. All 32 final registers, halt PC, and halt reason are checked. Fixed random seeds support reproduction.

The default suite generates 20 random programs with 150 random instructions each, plus directed arithmetic, byte/halfword memory, branch, jump, and fault cases. Every program runs both without extra waits and with random 0–3-cycle waits. The testbench asserts request stability while waiting and records observed extra wait cycles.

Coverage gates require all 38 normally retiring instruction categories, ECALL/EBREAK stops, taken/not-taken outcomes for all six branch types, halt reasons 1–8, and at least one observed wait cycle. Category coverage does not establish exhaustive operand coverage, RTL line/toggle coverage, or official ISA compliance.

Outputs include `reports/regression.json`, `regression.html`, per-case images/traces under `reports/cases/`, and a smoke VCD. Reports record source/image SHA256 values, tool versions, cycles, and retirements.

## Integration tests

- `tb_peripherals`: synchronous BRAM, byte writes, GPIO, invalid addresses, duplicate-response protection, UART TX/RX, busy, overflow, framing error, and write-one-to-clear behavior.
- `tb_debug`: actual simulated 8N1 signal levels driven by Python-generated frames; HALT, RESET, READ_REG, READ_MEM, WRITE_MEM, STEP, RUN, STATUS, CRC errors, argument errors, bus errors, and run timeout.
- `tb_demo`: executes `firmware/demo.hex` from instruction BRAM, emits `RV32I OK\r\n` through the custom UART, sets GPIO=15, and stops on EBREAK.
- `test_host`: known CRC vector, corruption of every byte, and client replay of real RTL responses, including short reads, input noise, and error responses.

Simulation uses divider 16 for speed; the board uses 10 MHz and divider 87. Simulation verifies logic, while physical clock error, signal quality, and serial-driver behavior need hardware testing.

## Synthesis and timing

`yosys -s scripts/synth_yosys.ys -l reports/synthesis-yosys.log` (or `yowasp-yosys`) performs Artix-7 synthesis and structural checks. A synthesized netlist alone does not establish routed timing.

`vivado -mode batch -source scripts/build_vivado.tcl -tclargs basys3` generates utilization, setup/hold, DRC, and CDC reports and withholds the bitstream on negative timing slack or DRC errors. Other target names are `arty35` and `arty100`; only Basys3 implementation and physical results are recorded.

## Physical FPGA verification

`host/board_regression.py` loads programs over the real debug UART, compares final CPU registers, PC, halt reason, and touched data memory, and records board/bitstream metadata. The recorded Basys3 run passed **141/141 programs**. Unlike simulation, it does not capture a retirement trace for every physical instruction.

`host/board_bringup.py` passed seven additional checks covering malformed-frame recovery, repeated software reset with BRAM retention, single stepping, and GPIO register patterns. The user visually confirmed LD0–LD3. See the [report](../reports/hardware/SUMMARY.md) and [commands](basys3-bringup.md).

`host/instruments.py` provides PyVISA/SCPI connections and a Saleae Logic 2 capture adapter. Oscilloscope trigger/waveform commands must be implemented for the actual model. No connected-instrument capture, external peripheral-UART loopback, or ILA capture has been completed.
