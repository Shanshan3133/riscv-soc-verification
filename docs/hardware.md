# Hardware Requirements

## Minimum setup

- One Basys3, Arty A7-35T, or Arty A7-100T. Basys3 is the physically validated board; its recorded utilization confirms the design fits. Arty constraints are supplied but not physically tested.
- A data-capable USB cable for the board. Onboard USB-JTAG and USB-UART provide programming and debug communication without an additional programmer.
- A computer with Vivado and Python. Allow sufficient installation/build storage; 16 GB RAM is a practical starting point and 32 GB provides more headroom.
- Jumper leads for Pmod connections and a common ground when adding external equipment.

## Optional digital capture and peripheral testing

- A Python-controlled logic analyzer supporting 3.3 V signals and at least eight digital channels. At the default 10 MHz SoC clock, consider 50–100 MS/s for single-cycle events and check the actual rate with the required channels enabled.
- Saleae Logic 8 can use the Logic 2 Automation API; it is not a SCPI instrument. Check existing equipment and its automation interface before purchasing more hardware.
- A 3.3 V USB-TTL adapter for independent peripheral-UART communication. For basic physical loopback, one jumper between UART TX and RX is sufficient, with an appropriate test program. Do not connect RS-232 levels or 5 V TTL to FPGA pins.
- Optional Pmod adapters or a small breadboard for stable connections.

## Optional analog measurements

A SCPI/LAN/USB-controlled oscilloscope can measure edges, pulse widths, and electrical behavior. It is not required for CPU functional regression. Additional SPI peripherals can be added later.

## Connections

Computer USB -> board for programming and debug UART. Peripheral UART -> Pmod TX/RX -> optional 3.3 V USB-TTL adapter. Analyzer -> Pmod event pins and GND. Confirm board revision and pin mapping before wiring. Internal ILA capture uses FPGA resources and does not require an external instrument, but needs an instrumented build.

References: [Arty A7](https://digilent.com/shop/arty-a7-100t-artix-7-fpga-development-board/), [Basys3](https://digilent.com/shop/basys-3-amd-artix-7-fpga-trainer-board-recommended-for-introductory-users/), [Saleae automation](https://docs.saleae.com/automation).

This document does not quote current prices. Existing or borrowed equipment is sufficient where compatible; the physical CPU tests were completed using the board and USB connection alone.
