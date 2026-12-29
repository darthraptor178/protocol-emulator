![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg)

# Reprogrammable protocol emulator

A small chip that learns wire protocols from loaded programs. Entry in progress for the Jane Street protocol emulator ASIC competition, using Tiny Tapeout on IHP 130 nm CMOS5L.

**Status:** early. The engine transmits UART and arbitrary pulses on one pin. It cannot receive yet.

- [How it works and how to use it](docs/info.md)
- [AI use](docs/ai-use.md)
- `src` holds the hardware, `firmware` the programs, `tools` the assembler and `test` the tests

## Run the tests

```
bash tools/check_tools.sh
python3 -m venv ~/.venvs/tt && source ~/.venvs/tt/bin/activate
pip install -r test/requirements.txt
cd test && make
```

Licensed under Apache-2.0. Built from the [Tiny Tapeout template](https://github.com/TinyTapeout/ttihp-verilog-template).
