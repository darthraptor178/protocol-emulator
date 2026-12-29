## How it works

This is the first build of a reprogrammable protocol emulator. The current engine drives one pin from a loaded program of up to 16 instructions.

Each 16-bit instruction holds the pin for a set number of clocks. `LOW` and `HIGH` set the level. `SHIFT` outputs the next bit of the payload byte, lowest bit first. Loading a different program changes the waveform without changing the hardware.

The engine cannot read a protocol pin or branch yet. UART receive, SPI and I2C are planned.

## How to test

Hold `rst_n` low for one clock, then release it. Put data on `ui_in` and a command on `uio_in[2:0]`. Return the command to 0 for one clock between commands.

| Command | Effect |
|---|---|
| 1 | Clear the program |
| 2 | Hold the low byte of an instruction |
| 3 | Store the instruction, using this as the high byte |
| 4 | Run the program with this payload byte |

`uo_out[4]` is TX and `uo_out[0]` is high while a program runs. Inputs must be synchronous to `clk`.

To simulate, run `make` in `test`.

## External hardware

None.
