from pathlib import Path
import sys

def assemble(source):
    words = []
    for i, line in enumerate(source.splitlines(), 1):
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        op, delay = fields
        cycles = int(delay)
        if not 1 <= cycles <= 16384:
            raise ValueError(f"line {i}: invalid duration")
        opcode = ("LOW", "HIGH", "SHIFT").index(op)
        words.append((opcode << 14) | (cycles - 1))
    if not 1 <= len(words) <= 16:
        raise ValueError("expected 1 to 16 instructions")
    return words

if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(" ".join(f"{w:04x}" for w in assemble(Path(name).read_text())))
