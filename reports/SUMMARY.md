# Verification Results

## Recorded local RTL and synthesis evidence

- CPU differential simulation: **122/122 runs passed**.
- Covered 38/38 normally retiring instruction categories, ECALL/EBREAK, and halt reasons 1–8.
- Taken/not-taken outcomes covered for all six branch types; 7,831 extra wait cycles actually observed.
- Compared 6,902 instruction retirements plus all final registers and halt states.
- UART/BRAM/GPIO, serial debug, and demo-firmware RTL integration suites passed.
- Checked 35 valid debug responses; rejected three frames with bad CRC, bad tail, or nonzero reserved request field; truncated-frame recovery passed.
- Python client checks passed for a known CRC vector, byte corruption, and replay of real RTL responses.
- Yosys 0.69 structural synthesis passed: 8 RAMB36E1, 4,309 LUT1–6 cells, and 1 MMCM. The exact creator string is preserved in `summary.json` and the synthesis log.

Yosys technology-mapped cell counts differ from Vivado packed/routed utilization. They are not routed slice counts or evidence of timing closure. Basys3 timing and hardware results are recorded below; other boards have not been implemented or physically tested.

`summary.json` is the initial local-tool snapshot: its `not_executed` list describes that historical stage, before later Vivado and board validation. The current physical evidence is in `hardware/`.

## Basys3 Physical Validation — 2026-10-28

- Vivado 2025.2 JTAG programming succeeded; FPGA DONE=1. Only volatile FPGA configuration was written, not Flash.
- COM4 / 115200 / 8N1; SoC clock 10 MHz.
- Physical CPU differential regression: **141/141 PASS**, comprising 41 directed tests and 100 random programs.
- Compared all 32 final registers, PC, halt reason, and data memory touched by each program. No per-instruction retirement trace was captured on hardware.
- **7/7 additional checks passed:** invalid CRC, invalid tail, nonzero reserved request field, truncated-frame timeout recovery, 20 software resets preserving BRAM and clearing checked registers, single stepping followed by execution to EBREAK, and GPIO output-register patterns.
- Final GPIO=15; the user visually confirmed that all four LEDs LD0–LD3 lit.
- Routed timing: WNS=79.920 ns, WHS=0.072 ns, TNS/THS=0; zero unconstrained internal endpoints.
- Final DRC: zero violations. Resources: 3,083 LUTs, 1,871 flip-flops, 8 RAMB36 blocks.
- Methodology warnings remain for a LUT driving asynchronous preset on the reset synchronizer and for BRAM output registers not merged into the RAM blocks. They were not suppressed or downgraded. External asynchronous UART/GPIO ports use false paths; static timing does not prove their pin-level signal quality.

### Fixes validated in this run

Added Basys3 configuration-voltage settings from Digilent's master XDC and a synchronous reset stage after the reset synchronizer to remove asynchronous BRAM-control DRC warnings. Reran RTL UART/peripheral/demo integration and Python protocol tests, then synthesis, placement/routing, and bitstream generation before physical tests.

### Evidence

- `board-regression.json`: per-program PASS/FAIL, elapsed time, and image hashes.
- `bringup.json`: protocol recovery, software-reset, single-step, and GPIO register checks. Its original limits field records the scope at execution time.
- `program-vivado.log`: actual board JTAG programming and DONE state.
- `manifest.json`: board metadata and bitstream/source hashes for the recorded run.
- `timing.rpt`, `utilization.rpt`, `drc.rpt`, and `cdc.rpt`: implementation reports.

### Validation scope

The complete SoC has been implemented on the FPGA and core system functionality has passed physical testing. Peripheral-UART pin loopback, external analyzer/oscilloscope capture, ILA, physical-button reset, power cycling, temperature/voltage variation, and extended reliability testing have not been completed. These FPGA results are not official ISA compliance certification or actual ASIC post-silicon validation.

Reproduction commands: [Basys3 bring-up guide](../docs/basys3-bringup.md).
