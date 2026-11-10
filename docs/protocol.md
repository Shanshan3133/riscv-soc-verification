# Debug Protocol v1

Frames contain exactly 16 bytes and use UART 8N1. `board_top` uses a 10 MHz clock and divider 87, approximately 114,943 baud; configure the host for 115,200 baud. The standalone UART default divider is 868 for a 100 MHz clock. All multibyte fields are little-endian.

| Byte(s) | Field |
| --- | --- |
| 0 | `A5` |
| 1 | Command; response command is request command OR `80` |
| 2 | Sequence number, echoed in the response |
| 3 | Must be zero in requests; status code in responses |
| 4–7 | Request address; current PC in responses |
| 8–11 | Request/response data |
| 12–13 | CRC16-CCITT-FALSE over bytes 0–11: poly `1021`, init `FFFF`, xorout `0` |
| 14–15 | `5A C3` |

Status codes: **0** success, **1** invalid argument/command, **2** disallowed CPU state, **3** bus error, **4** RUN timeout. Invalid CRC/tail frames are discarded without changing SoC state. An incomplete frame is discarded after `FRAME_TIMEOUT` idle clock cycles.

## Commands

| ID | Command | Arguments/result |
| --- | --- | --- |
| 1 | HALT | Returns halt reason |
| 2 | RESET | Resets CPU, GPIO, and peripherals; preserves BRAM |
| 3 | READ_REG | data = register index 0–31; returns value |
| 4 | READ_MEM | address; returns one word |
| 5 | WRITE_MEM | address/data; writes one full word |
| 6 | STEP | Executes one instruction; successful step has halt reason 9 |
| 7 | RUN | data = nonzero maximum run cycles; returns halt reason |
| 8 | STATUS | data bit 0 = halted; bits 4:1 = halt reason |

The CPU starts halted at PC=0. READ/WRITE/STEP require a halted CPU. After EBREAK or an exception, RESET is required rather than continuing past the trap. RUN timeout stops at an instruction boundary and returns status 4; the host must check error responses.

Halt reasons: **0** reset, **1** EBREAK, **2** ECALL, **3** illegal instruction, **4** instruction misalignment, **5** load misalignment, **6** store misalignment, **7** instruction-fetch access error, **8** data-access error, **9** manual/single-step halt.

Requests are strictly serialized: read the entire previous response before sending another request. The bridge discards extra bytes while executing a command. HALT cannot interrupt an active RUN command through the same transport; use an appropriate run budget. CRC detects transmission errors and does not provide authentication. Current slaves guarantee a response; additional slaves would require bus-timeout handling.

Example after programming the board:

```sh
python host/client.py --port COM4 --image firmware/smoke.hex
```

The protocol has been exercised both with simulated UART waveforms and with the physical Basys3 debug serial connection. See [hardware evidence](../reports/hardware/SUMMARY.md).
