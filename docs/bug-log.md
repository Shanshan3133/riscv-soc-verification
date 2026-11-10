# Debugging Case Studies

## Arithmetic right shift lost sign extension

**Detection:** retirement-by-retirement comparison between RTL and the independent Python model.

In `alu_edges` at PC=0x58, arithmetic right shift of `0x80000000` by 31 should produce `0xFFFFFFFF`, but produced `0x00000001`. Random seed 0 also exposed the issue at PC=0x128.

**Cause:** a SystemVerilog conditional expression combined `$signed(a) >>> shift` with unsigned `a >> shift`. Expression type propagation introduced an unsigned context into the arithmetic shift.

**Fix:** compute arithmetic and logical shifts in explicit if/else branches instead of a mixed-signedness conditional expression. Directed negative-value/31-bit-shift cases and fixed random seeds remain in regression. Results are in `reports/regression.json`.

## RESET response returned the previous PC

The end-to-end serial test ran smoke to PC=12, then issued RESET. The response still reported PC=12. Reset and response generation used nonblocking updates on the same edge, so the response observed the previous PC. A `RESET_SETTLE` state now waits for CPU reset before forming the reply. The test checks PC=0 and x1=0.

## Memories failed block-RAM mapping

Yosys Artix-7 synthesis reported `no valid mapping found`. Instruction/data memories and peripheral responses shared an `rdata` register, preventing extraction of dedicated synchronous BRAM read ports. Each memory now has its own synchronous read register; peripheral responses use `aux_data`, selected by `response_target`. SoC, UART, debug-bridge, and firmware integration tests were rerun after the fix.

## Vivado board constraints and reset control

The initial Vivado run rejected `foreach` loops in XDC. Pin constraints were expanded into individual `set_property` commands. Later DRC identified missing configuration-voltage properties and asynchronous control reaching BRAM enables.

The Basys3 constraints now set `CONFIG_VOLTAGE=3.3` and `CFGBVS=VCCO` according to Digilent's master XDC. A synchronous reset stage was added after the reset synchronizer to isolate BRAM control from asynchronous reset assertion. RTL integration tests, implementation, and physical-board tests passed after these changes. Final DRC contains zero violations; remaining methodology warnings are listed in the hardware report.
