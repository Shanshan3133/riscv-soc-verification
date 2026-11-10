# Milestones and Validation Status

## Completed

- Original RV32I CPU, synchronous BRAM/bus, UART/GPIO, serial debug bridge, single stepping, program loading, and Python protocol tools.
- Local differential RTL regression, peripheral/debug integration, and end-to-end simulated UART demo output.
- Basys3 Vivado synthesis, placement/routing, setup/hold checks, final DRC, and bitstream generation.
- Physical JTAG programming, debug serial communication, **141/141 CPU test programs**, and **7/7 additional hardware checks**.
- LD0–LD3 illumination confirmed by the user.
- Public GitHub repository and an initial successful GitHub Actions simulation run.

Evidence is in `reports/`; see [physical validation](../reports/hardware/SUMMARY.md). The complete SoC is on the FPGA. Remaining tasks below extend validation rather than represent an unimplemented core system.

## Provided but not physically validated

Arty A7 constraints, SCPI connection support, and Saleae capture adapters. Their presence does not imply successful testing on those boards or instruments.

## Remaining optional validation

Peripheral-UART pin loopback, ILA capture, external logic-analyzer/oscilloscope measurements, physical-button reset, power-cycle/reprogramming checks, and extended reliability/temperature/voltage testing. These require different combinations of manual actions, a jumper, or instruments; not all require new hardware.
