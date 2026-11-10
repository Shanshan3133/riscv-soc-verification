# RV32I SoC and Automated FPGA Verification

A custom multicycle Verilog/SystemVerilog processor with synchronous block RAM, a Wishbone-style bus, UART/GPIO peripherals, and a CRC-protected serial debug bridge. Implemented and tested on a **Digilent Basys3** using Vivado 2025.2, with Python automation for program loading and hardware regression.

## Verified results

| Check | Recorded result |
| --- | --- |
| Physical FPGA CPU regression | **141/141 programs passed**: 41 directed tests and 100 random programs |
| Additional hardware checks | **7/7 passed**: malformed-frame recovery, reset retention, single stepping, and GPIO register patterns |
| GPIO visual confirmation | LD0–LD3 lit; confirmed by the user |
| RTL differential simulation | **122/122 runs passed**, comparing 6,902 instruction retirements |
| SoC clock | 10 MHz, derived from the board's 100 MHz clock |
| Routed setup / hold slack | 79.920 ns / 0.072 ns |
| Final Vivado DRC | Zero violations |
| Routed resources | 3,083 LUTs, 1,871 flip-flops, 8 RAMB36 blocks |

The complete SoC has been programmed onto the FPGA and its core functionality has been tested on the board. External peripheral-UART loopback, instrument capture, and extended reliability testing remain separate, uncompleted validation tasks. Methodology warnings are documented rather than suppressed. These results are not ASIC post-silicon testing or official RISC-V ISA certification.

See the [hardware validation report](reports/hardware/SUMMARY.md), [RTL report](reports/regression.html), and [Basys3 reproduction guide](docs/basys3-bringup.md).

## Run the simulation tests

From the repository root, using Python 3.12+ and Icarus Verilog 12/13:

```powershell
# Windows only: install project-local tools if Icarus is not already available.
python scripts/setup_windows.py
python scripts/test_all.py
```

The setup script installs tools under `.tools/` without changing the system PATH. Alternatively, set `IVERILOG` to the compiler's absolute path. On Linux, install Python and Icarus Verilog and use the same test entry point. No FPGA, RISC-V cross-compiler, or pytest installation is required for simulation.

The suite runs CPU differential tests, peripheral/debug/demo integration tests, and Python client replay tests. Reports are in [reports/](reports/). For a larger simulation run:

```sh
python verification/run.py --seeds 100
```

## Features

- Multicycle RV32I: integer arithmetic, logic, shifts, branches, jumps, byte/halfword/word loads and stores, FENCE, and observable ECALL/EBREAK stops.
- An independent Python instruction model for retirement-by-retirement simulation comparison.
- A single-outstanding-transaction, Wishbone-style bus with byte enables and error responses.
- Synchronous 16 KiB instruction BRAM and 16 KiB data BRAM.
- Custom UART with 8N1 framing, busy handling, receive overflow/framing errors, and a configurable divider; GPIO with byte writes.
- An independent UART debug bridge with CRC16 framing, program loading, memory/register access, single stepping, bounded execution, halt, and reset.
- Python physical-board regression runner, SCPI connection support, and a Saleae automation adapter. Instrument adapters have not been validated against connected instruments.
- Basys3/Arty A7 constraints, MMCM clocking, Vivado implementation checks, Yosys synthesis, and a GitHub Actions simulation workflow. Only Basys3 has been physically tested.
- A generated demo image and equivalent assembly: emits `RV32I OK`, sets GPIO to 15, and stops on EBREAK. End-to-end peripheral UART output is verified in simulation.

This is an unprivileged, stop-on-trap educational SoC with an original CPU RTL implementation. It does not implement CSRs, interrupts, M-mode, multiply/divide, compressed instructions, caches, DDR, or an operating system.

## Build for FPGA

```sh
vivado -mode batch -source scripts/build_vivado.tcl -tclargs basys3
```

Use `board_top` as the implementation top. The script also accepts `arty35` or `arty100`. It generates timing, utilization, DRC, and CDC reports and withholds the bitstream on negative setup/hold slack or DRC errors. JTAG programming is a separate step; see the [bring-up guide](docs/basys3-bringup.md).

## Documentation

1. [Architecture and memory map](docs/architecture.md)
2. [Verification and coverage](docs/verification.md)
3. [Debug protocol](docs/protocol.md)
4. [Debugging case studies](docs/bug-log.md)
5. [Board build and wiring](docs/board.md)
6. [Hardware requirements](docs/hardware.md)
7. [Milestones and remaining validation](docs/milestones.md)

Source layout: `rtl/`, `verification/`, `firmware/`, `host/`, `constraints/`, `scripts/`, and `reports/`.

References: [RISC-V specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html), [Digilent master constraints](https://github.com/Digilent/digilent-xdc), and [Saleae Automation API](https://docs.saleae.com/automation).
