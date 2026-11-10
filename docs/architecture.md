# Architecture v1

## CPU

The core has a 32-bit PC and 32 integer registers. Register x0 is hardwired to zero. Reset sets PC to zero and leaves the CPU halted. Its multicycle state machine follows `BOUNDARY -> FETCH -> EXEC -> [MEM] -> COMMIT -> BOUNDARY`. Memory transactions complete before instruction retirement. FENCE satisfies the ordering requirements of this single-master implementation.

All 38 normally retiring instruction categories in the project's RV32I coverage model are implemented. ECALL, EBREAK, and faults enter observable halt states. There are no CSRs, interrupts, or privileged modes. Instructions require four-byte alignment; halfword and word accesses require natural alignment. JALR clears target bit 0 and stops if bit 1 is set. Illegal instructions and failed accesses must not write back a register.

The CPU embeds its register array and a third read-only debug port. `rtl/core/regfile.sv` is a separate two-read/one-write module retained from the initial skeleton; the main core does not instantiate it.

## Memory map and peripherals

| Address range | Function |
| --- | --- |
| `0x00000000–0x00003FFF` | 16 KiB instruction BRAM, writable through the debug host |
| `0x10000000–0x10003FFF` | 16 KiB data BRAM |
| `0x20000000–0x200000FF` | UART; only offsets +0, +4, +8, and +12 are valid |
| `0x20000100–0x200001FF` | GPIO; only offsets +0 and +4 are valid |

Memory is little-endian. Instruction BRAM initially contains EBREAK; data BRAM initially contains zero. `PROG_HEX` can override the initial program. RESET preserves BRAM contents. `sel` selects written byte lanes. Peripheral register addresses must be four-byte aligned. There is no execute-permission protection.

### UART

- **+0 TXDATA:** sends the low byte; a write while busy returns an error.
- **+4 RXDATA:** reading clears receive-valid; writing returns an error.
- **+8 STATUS:** bit 0 TX-ready, bit 1 busy, bit 2 RX-valid, bit 3 overflow, bit 4 framing error. Write one to clear bits 3/4.
- **+12 BAUD_DIV:** full-word writes only, minimum divider 4. Changes during transmit or receive return an error.

An incoming byte cannot overwrite an unread byte; overflow is flagged. An invalid stop bit does not commit a byte. The receive input uses a two-stage synchronizer.

### GPIO

Offset +0 OUTPUT supports byte enables; +4 INPUT is read-only. Board switches SW0–SW3 pass through two synchronizer stages into INPUT[3:0]. LEDs LD0–LD3 reflect OUTPUT[3:0].

## Bus and debug ownership

The custom bus is Wishbone-style, without a claim of formal Wishbone compliance. It uses 32-bit byte addresses/data and four byte enables. Requests contain `cyc/stb/we/addr/wdata/sel`; responses contain `ack/err/rdata`. Only one transaction may be outstanding. Requests remain stable while waiting, and ack/err are mutually exclusive. A sustained request generates one response and executes once; the requester must deassert before another transaction. Unmapped addresses return an error.

Each BRAM has a dedicated synchronous read port. Peripheral responses use a separate register to preserve block-RAM inference. The debug bridge owns the bus only while the CPU is halted and has no active bus request. Commands are serialized; additional input is discarded while RUN is executing. See [the protocol](protocol.md).

## Clocking and interfaces

`board_top` uses an Artix-7 MMCM to derive 10 MHz from the board's 100 MHz oscillator and distributes it through a BUFG. Reset is requested before lock, synchronized for release, and registered synchronously before driving the system's BRAM control path. UART divider 87 gives approximately 114,943 baud.

`fpga_top` is the simulation-friendly logic wrapper. Its inherited `clk100` port name does not indicate the frequency supplied by `board_top`, which is 10 MHz. Use `board_top` for implementation. The onboard USB-UART is dedicated to debugging; the custom peripheral UART uses separate Pmod pins.

`observe[0..5]` expose bus request, bus acknowledge, write enable, retirement-valid, halted, and nonzero halt reason. Full internal address/data capture can be added with Vivado ILA; no ILA capture has been completed. The retirement interface provides PC, instruction, destination register/value, and memory address/data.

The workflow resembles post-silicon validation but runs on FPGA, not fabricated ASIC silicon. Functional coverage is distinct from RTL line/toggle coverage and official ISA certification.
