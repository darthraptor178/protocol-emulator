#!/usr/bin/env bash
# Lists which tools are installed. Changes nothing.
for t in git gh python3 make iverilog vvp yosys sby verilator gtkwave; do
  if p=$(command -v "$t"); then printf 'found    %-10s %s\n' "$t" "$p"; else printf 'MISSING  %s\n' "$t"; fi
done
python3 --version
iverilog -V 2>/dev/null | head -1
yosys -V 2>/dev/null
exit 0
