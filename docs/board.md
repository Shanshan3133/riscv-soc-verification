# FPGA Build and Wiring

The complete SoC has been programmed and tested on Basys3. See the [physical validation report](../reports/hardware/SUMMARY.md) and [reproduction commands](basys3-bringup.md). Arty A7 constraints are provided but have not been physically validated.

## Build

From the repository root:

```sh
vivado -mode batch -source scripts/build_vivado.tcl -tclargs basys3
```

The script also accepts `arty35` and `arty100`. The top is `board_top`: 100 MHz input, 10 MHz MMCM output, approximately 115200 baud UART. `build/<board>/` contains utilization, setup/hold, DRC, CDC, and bitstream outputs. Negative setup/hold slack or DRC errors prevent bitstream generation. Building does not automatically program the board.

Constraints derive from Digilent master files. Confirm the actual PCB revision and mapping, particularly for Arty A7-100T. The default memory image is EBREAK/zero; the CPU starts halted and programs are loaded through the debug UART. DDR and an external JTAG programmer are unnecessary.

## Pmod JA

| Physical pin | Function |
| --- | --- |
| 1 | Peripheral UART TX -> USB-TTL RX |
| 2 | Peripheral UART RX <- USB-TTL TX |
| 3 / 4 | Bus request / acknowledge |
| 7 / 8 | Write enable / retirement-valid |
| 9 / 10 | Halted / nonzero halt reason |
| 5 / 11 | GND; connect a common ground |
| 6 / 12 | 3.3 V supply; do not connect a signal probe here |

UART pins use 3.3 V TTL levels. The onboard USB-UART connects to the debug client. The independent peripheral UART can be looped back or connected to a USB-TTL adapter; this physical path has not yet been tested. Arty BTN0 or the Basys3 center button requests reset. SW0–SW3 are inputs and LD0–LD3 are outputs.

At 10 MHz, one cycle is 100 ns. For external single-cycle event capture, consider 50–100 MS/s at the actual enabled channel count. Slower equipment can observe UART first, or the clock/divider can be adjusted together. The exposed event pins do not replace full internal bus inspection; use ILA for that purpose.

## Host software

Serial-only testing requires `pyserial`. The complete optional dependency list is in `requirements-hardware.txt`. Instrument capture additionally needs the device's drivers, a VISA backend, or a Logic 2 automation server.

```sh
python host/client.py --port COM4 --image firmware/demo.hex
python host/board_regression.py --port COM4 --board Basys3 --bitstream build/basys3/riscv_soc.bit --seeds 100
```

The demo emits `RV32I OK` on the separate peripheral UART, not the onboard debug connection. Its UART output has been verified in simulation. The board runner initializes the data words touched by each test, compares final state, and records a bitstream hash.

Sources: [Arty A7-35 master XDC](https://github.com/Digilent/digilent-xdc/blob/master/Arty-A7-35-Master.xdc), [Basys3 master XDC](https://github.com/Digilent/digilent-xdc/blob/master/Basys-3-Master.xdc).
