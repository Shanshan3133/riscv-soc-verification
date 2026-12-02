<p align="center">
  <img src="docs/assets/project-banner.svg" alt="RV32I SoC on Basys3: 141 of 141 hardware programs passed, 7 of 7 bring-up checks passed, 10 MHz SoC clock, zero final DRC violations" width="100%">
</p>

<h1 align="center">RV32I SoC &amp; Automated FPGA Validation</h1>

<p align="center">An original processor implementation. A physical Basys3 deployment. A reproducible Python validation workflow.</p>

<p align="center">
  <a href="https://github.com/Shanshan3133/riscv-soc-verification/actions/workflows/verify.yml"><img src="https://github.com/Shanshan3133/riscv-soc-verification/actions/workflows/verify.yml/badge.svg?branch=main" alt="RTL regression workflow status"></a>
  <img src="https://img.shields.io/badge/HDL-SystemVerilog-59e1e8?style=flat-square&amp;labelColor=111e31" alt="HDL: SystemVerilog">
  <img src="https://img.shields.io/badge/Board-Basys3-90e6bb?style=flat-square&amp;labelColor=111e31" alt="Board: Digilent Basys3">
  <img src="https://img.shields.io/badge/Tools-Vivado%20%2B%20Python-ffca79?style=flat-square&amp;labelColor=111e31" alt="Tools: Vivado and Python">
</p>

<p align="center">
  <a href="#architecture">Architecture</a> &nbsp;|&nbsp;
  <a href="#measured-results">Measured results</a> &nbsp;|&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;|&nbsp;
  <a href="reports/hardware/SUMMARY.md">Hardware evidence</a> &nbsp;|&nbsp;
  <a href="#documentation">Documentation</a>
</p>

---

A custom **multicycle RV32I SoC**, implemented in Verilog/SystemVerilog and tested on a **Digilent Basys3**. The system combines a CPU, synchronous instruction/data BRAM, a Wishbone-style bus, UART/GPIO peripherals, and a CRC-protected serial debug bridge. Python tools load programs, control execution, and compare hardware results against an independent instruction-set model.

The complete SoC has been programmed onto the FPGA. The recorded board run passed **141 test programs and seven additional bring-up checks**; LD0-LD3 illumination was also visually confirmed. FPGA validation, simulation coverage, and uncompleted external-interface measurements are documented separately.

## Start here

| Goal | Entry point |
| --- | --- |
| Review the physical test evidence | [Hardware report](reports/hardware/SUMMARY.md) / [Per-program results](reports/hardware/board-regression.json) |
| Understand the implementation | [Architecture](docs/architecture.md) / [CPU RTL](rtl/core/rv32_core.sv) |
| Reproduce the board run | [Basys3 bring-up guide](docs/basys3-bringup.md) |
| Inspect a real debugging example | [Debugging case studies](docs/bug-log.md) |
| Run the project without a board | [Simulation quick start](#quick-start) |

## Architecture

![System architecture: Python host, debug bridge, RV32I CPU, shared fabric, BRAM, UART and GPIO](docs/assets/architecture.svg)

The onboard **USB-UART is the debug connection**. A separate custom UART peripheral uses **Pmod pins**. The debug bridge can load memory and inspect registers while the CPU is halted; the CPU executes through the same fabric when running.

| Block | Implementation |
| --- | --- |
| CPU | Multicycle RV32I; 32-bit PC, 32 registers, observable trap/halt reasons |
| Memory | 16 KiB instruction BRAM + 16 KiB data BRAM; byte-enabled writes |
| Fabric | Wishbone-style, one outstanding transaction, explicit error responses |
| Peripherals | UART 8N1 with busy/overflow/framing handling; GPIO input/output |
| Debug | CRC16 frames; load, read/write, halt, reset, single-step, bounded run |
| Clocking | Board 100 MHz -> MMCM + BUFG -> 10 MHz SoC |

See the [memory map](docs/architecture.md#memory-map-and-peripherals) and [serial protocol](docs/protocol.md) for interface details.

## Measured results

Recorded physical validation: **October 28, 2026 / Basys3 / Vivado 2025.2**. These are implementation/test snapshots; the workflow badge above reflects current simulation CI.

| Validation layer | Result | Evidence |
| --- | --- | --- |
| Physical CPU regression | **141/141 passed**: 41 directed + 100 random programs | [Board regression JSON](reports/hardware/board-regression.json) |
| Additional board checks | **7/7 passed**: recovery, reset retention, stepping, GPIO | [Bring-up JSON](reports/hardware/bringup.json) |
| RTL differential simulation | **122/122 passed**, 6,902 retirements compared | [Simulation JSON](reports/regression.json) |
| Routed setup / hold | **+79.920 ns / +0.072 ns**, TNS/THS = 0 | [Timing report](reports/hardware/timing.rpt) |
| Final design-rule check | **0 violations** | [DRC report](reports/hardware/drc.rpt) |
| Routed utilization | **3,083 LUTs / 1,871 FFs / 8 RAMB36** | [Utilization report](reports/hardware/utilization.rpt) |

**What is compared:** simulation checks each retired instruction; physical regression checks all final registers, PC, halt reason, and data memory touched by each program. The board run does not capture a retirement trace for every instruction. Source and bitstream hashes are recorded in the [hardware manifest](reports/hardware/manifest.json).

<details>
<summary><strong>Verification boundaries and remaining checks</strong></summary>

The hardware checks include malformed CRC/tail/reserved-field handling, truncated-frame recovery, 20 software resets, single stepping, and GPIO register patterns. The user separately confirmed that LD0-LD3 lit.

Peripheral-UART pin loopback, ILA capture, external logic-analyzer/oscilloscope measurements, physical-button reset, power cycling, and extended reliability testing have not been completed. SCPI/Saleae adapters are provided but have not been exercised with connected instruments. Arty A7 constraints are supplied; only Basys3 has physical validation evidence.

Final DRC is clean, but methodology warnings remain for the reset synchronizer's asynchronous preset path and BRAM output-register packing. They are listed in the [hardware report](reports/hardware/SUMMARY.md), not suppressed. External asynchronous UART/GPIO paths use false-path constraints; internal timing closure does not prove external signal quality.

This is an unprivileged, stop-on-trap educational SoC. It does not implement CSRs, interrupts, M-mode, multiply/divide, compressed instructions, caches, DDR, or an OS. These results do not constitute official ISA compliance certification or ASIC post-silicon testing.

</details>

## Quick start

### 1. Run simulation - no board required

Requirements: **Python 3.12+** and **Icarus Verilog 12/13**. No RISC-V cross-compiler or pytest installation is required.

```sh
git clone https://github.com/Shanshan3133/riscv-soc-verification.git
cd riscv-soc-verification
python scripts/test_all.py
```

On Windows, first run `python scripts/setup_windows.py` if Icarus is not installed. Tools are installed under `.tools/` without changing the system PATH. On Linux, install Icarus through your package manager and use `python3` if needed. Alternatively, set `IVERILOG` to an absolute compiler path.

The suite runs CPU differential tests, peripheral/debug/demo integration, and Python client replay tests. Results are written to `reports/`. For more random programs:

```sh
python verification/run.py --seeds 100
```

### 2. Build the FPGA image

Run with Vivado available on PATH:

```sh
vivado -mode batch -source scripts/build_vivado.tcl -tclargs basys3
```

Top module: `board_top`. Outputs: `build/basys3/`. The build emits timing, utilization, DRC, and CDC reports and withholds the bitstream on negative setup/hold slack or DRC errors. Building does not automatically program the board. Other target names are `arty35` and `arty100`.

### 3. Program and test Basys3

Connect a data-capable USB cable. Replace `YOUR_BOARD_SERIAL` and `COM4` with your board's values; close other serial terminals.

```sh
vivado -mode batch -source scripts/program_basys3.tcl -tclargs build/basys3/riscv_soc.bit YOUR_BOARD_SERIAL
python -m pip install pyserial
python host/client.py --port COM4
python host/board_regression.py --port COM4 --board Basys3 --bitstream build/basys3/riscv_soc.bit --seeds 100
python host/board_bringup.py --port COM4
```

Programming configures volatile FPGA memory, not board Flash. The final bring-up check leaves GPIO=15 for visual confirmation. See the [complete Windows guide](docs/basys3-bringup.md) for explicit Vivado paths and project-local Python dependencies.

## Debugging case studies

| Observed failure | Root cause and resolution |
| --- | --- |
| Arithmetic shift produced `0x00000001` instead of `0xFFFFFFFF` | Mixed signed/unsigned expression context; separated arithmetic and logical shift branches |
| RESET reply returned the previous PC | Response formed before nonblocking reset updates became visible; added a settle state |
| Memories failed block-RAM mapping | Shared response register prevented inference; separated synchronous memory read ports |
| Board implementation reported constraint/reset issues | Expanded XDC pin assignments, set configuration voltage, and registered system reset before BRAM control |

Each case links design decisions to verification evidence. [Read the debugging notes](docs/bug-log.md).

## Repository map

```text
rtl/             CPU, bus, peripherals, debug bridge, and board wrappers
verification/    Independent ISA model, test programs, and RTL testbenches
host/            Serial client, physical-board regression, instrument adapters
firmware/        Generated demo/smoke images and equivalent assembly
constraints/     Basys3 and Arty A7 pin/timing constraints
scripts/         Tool setup, synthesis, implementation, and JTAG programming
reports/         Recorded simulation, implementation, and physical-test evidence
docs/            Architecture, protocol, bring-up, and validation guides
```

## Documentation

| Design | Validation | Reproduction |
| --- | --- | --- |
| [Architecture & memory map](docs/architecture.md) | [Verification & coverage](docs/verification.md) | [Basys3 bring-up](docs/basys3-bringup.md) |
| [Debug protocol](docs/protocol.md) | [Hardware report](reports/hardware/SUMMARY.md) | [Board wiring](docs/board.md) |
| [CPU implementation](rtl/core/rv32_core.sv) | [Debugging notes](docs/bug-log.md) | [Hardware requirements](docs/hardware.md) |

[Milestones and remaining validation](docs/milestones.md) / [GitHub Actions](https://github.com/Shanshan3133/riscv-soc-verification/actions)

---

Built against the [RISC-V ISA specification](https://docs.riscv.org/reference/isa/unpriv/rv32.html), [Digilent master constraints](https://github.com/Digilent/digilent-xdc), and [Saleae Automation API documentation](https://docs.saleae.com/automation).
