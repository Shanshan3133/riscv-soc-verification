# Reproducing Basys3 Bring-Up

The recorded setup uses onboard USB-JTAG and USB-UART, COM4, 115200 baud, and 8N1. Only volatile FPGA configuration was programmed; configuration Flash was not written. Reprogram after power loss.

## Changes validated on the board

- `constraints/basys3.xdc` sets `CONFIG_VOLTAGE=3.3` and `CFGBVS=VCCO` using Digilent's official master XDC.
- `fpga_top.sv` adds a synchronously clocked reset register after the asynchronous-assert/synchronous-release synchronizer. This prevents asynchronous reset transitions from directly reaching BRAM control. MMCM LOCKED still requests reset while unlocked; reset releases after clock recovery.
- UART debug, peripheral, demo RTL integration, and Python protocol tests were rerun.
- Final Vivado DRC has zero violations and timing passes. Methodology still reports a LUT driving the synchronizer's asynchronous preset and BRAM output registers not merged into RAM blocks. Zero DRC violations does not mean every report is warning-free.

## Windows commands

Open PowerShell at the repository root. Replace the Vivado path, serial port, and board serial number with actual local values.

```powershell
$vivado = 'C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
& $vivado -mode batch -source scripts/build_vivado.tcl -tclargs basys3
& $vivado -mode batch -source scripts/program_basys3.tcl -tclargs build/basys3/riscv_soc.bit 210183BE6AA5

# Install pyserial locally without modifying the system Python environment.
python -m pip install --target .tools/python pyserial==3.5
$env:PYTHONPATH = (Join-Path $PWD '.tools/python')
python host/client.py --port COM4
python host/board_regression.py --port COM4 --board Basys3 --bitstream build/basys3/riscv_soc.bit --seeds 100
python host/board_bringup.py --port COM4
```

`program_basys3.tcl` requires the actual target serial number, checks the xc7a35t device, and checks DONE after programming. Close terminal software that could hold COM4 open. Run only one serial client at a time.

Regression compares final registers, touched data memory, PC, and halt reason. It does not acquire per-instruction retirement traces on hardware or establish official ISA compliance. Evidence is saved under `reports/hardware/`.

`board_bringup.py` leaves GPIO=15 for visual checking of LD0–LD3. Register readback alone cannot prove physical illumination; the user separately confirmed all four LEDs lit. Peripheral-UART pin loopback needs additional wiring and has not been performed.

Reference: [Digilent Basys3 master XDC](https://github.com/Digilent/digilent-xdc/blob/master/Basys-3-Master.xdc).
