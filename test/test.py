# SPDX-FileCopyrightText: © 2026 Tanish Waykole
# SPDX-License-Identifier: Apache-2.0
"""Pin-level tests. They touch ports only, so they also run on the built netlist."""
import sys
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from assemble import assemble  # noqa: E402

CLEAR, LOW_BYTE, HIGH_BYTE, START = 1, 2, 3, 4


async def reset(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())  # 50 MHz
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await FallingEdge(dut.clk)


async def send(dut, command, data=0):
    dut.uio_in.value = command
    dut.ui_in.value = data
    await FallingEdge(dut.clk)
    dut.uio_in.value = 0
    await FallingEdge(dut.clk)


async def load(dut, source):
    await send(dut, CLEAR)
    for word in assemble(source):
        await send(dut, LOW_BYTE, word & 0xFF)
        await send(dut, HIGH_BYTE, word >> 8)


def check(dut, tx, busy, note):
    out = int(dut.uo_out.value)
    got = ((out >> 4) & 1, out & 1)
    assert got == (tx, busy), f"{note}: (tx, busy) is {got}, expected {(tx, busy)}"


async def expect_uart(dut, byte, bit_clocks):
    """Expected levels come from the 8N1 frame format, not from the program."""
    await send(dut, START, byte)
    levels = [0] + [(byte >> i) & 1 for i in range(8)] + [1]
    for slot, level in enumerate(levels):
        for clock in range(bit_clocks):
            check(dut, level, 1, f"byte {byte:#04x} slot {slot} clock {clock}")
            await FallingEdge(dut.clk)
    check(dut, 1, 0, f"idle after byte {byte:#04x}")


@cocotb.test()
async def uart_at_115200(dut):
    await reset(dut)
    await load(dut, (ROOT / "firmware/uart.asm").read_text())
    for byte in (0x53, 0x00, 0xFF, 0x55, 0xAA):
        await expect_uart(dut, byte, 434)


@cocotb.test()
async def uart_every_byte_fast(dut):
    """Same hardware, different program: 4 clocks per bit."""
    await reset(dut)
    await load(dut, "LOW 4\n" + "SHIFT 4\n" * 8 + "HIGH 4\n")
    for byte in range(256):
        await expect_uart(dut, byte, 4)


@cocotb.test()
async def pulse_program(dut):
    await reset(dut)
    await load(dut, (ROOT / "firmware/pulse.asm").read_text())
    await send(dut, START)
    for clock in range(12):
        check(dut, int(3 <= clock < 5), 1, f"pulse clock {clock}")
        await FallingEdge(dut.clk)
    check(dut, 1, 0, "idle after pulse")


@cocotb.test()
async def reset_forgets_program(dut):
    await reset(dut)
    await send(dut, START, 42)
    check(dut, 1, 0, "start with no program")
    await load(dut, (ROOT / "firmware/uart.asm").read_text())
    await send(dut, START, 0)
    await ClockCycles(dut.clk, 600)
    await FallingEdge(dut.clk)
    check(dut, 0, 1, "mid-frame")
    dut.rst_n.value = 0
    await FallingEdge(dut.clk)
    check(dut, 1, 0, "in reset")
    dut.rst_n.value = 1
    await FallingEdge(dut.clk)
    await send(dut, START, 0)
    check(dut, 1, 0, "program must be reloaded after reset")
