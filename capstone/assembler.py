"""
assembler.py  –  Hack Assembler
Roll No : 2501010274
K       : 74
K mod 3 : 2  =>  Extra feature: print a warning if the same label is defined twice
"""

import sys
import os

# ---------------------------------------------------------------------------
# Pre-defined symbols
# ---------------------------------------------------------------------------
PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
    **{f"R{i}": i for i in range(16)},
}

# ---------------------------------------------------------------------------
# Translation tables
# ---------------------------------------------------------------------------
DEST = {
    "":    "000", "M":   "001", "D":   "010", "MD":  "011",
    "A":   "100", "AM":  "101", "AD":  "110", "AMD": "111",
}
JUMP = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}
COMP = {
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}


def clean(lines):
    """Strip comments, whitespace; drop blank lines."""
    result = []
    for raw in lines:
        line = raw.strip()
        idx = line.find("//")
        if idx != -1:
            line = line[:idx].strip()
        if line:
            result.append(line)
    return result


def first_pass(clean_lines):
    """
    Build the symbol table.
    Extra feature (K mod 3 == 2): warn if a label is defined more than once.
    """
    symbols = dict(PREDEFINED)
    rom_addr = 0
    seen_labels = {}      # label -> first ROM address (for duplicate warning)

    for line in clean_lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if label in seen_labels:
                # *** K mod 3 == 2 : duplicate-label warning ***
                print(f"WARNING: Label '{label}' defined again at ROM {rom_addr} "
                      f"(first defined at ROM {seen_labels[label]}). "
                      f"Using first definition.")
            else:
                seen_labels[label] = rom_addr
                symbols[label] = rom_addr
        else:
            rom_addr += 1

    return symbols


def second_pass(clean_lines, symbols):
    """Translate every instruction to 16-bit binary."""
    output = []
    next_var = 16

    for line in clean_lines:
        if line.startswith("(") and line.endswith(")"):
            continue   # label declaration – not an instruction

        if line.startswith("@"):
            # A-instruction
            value_str = line[1:]
            if value_str.lstrip("-").isdigit():
                value = int(value_str)
            else:
                if value_str not in symbols:
                    symbols[value_str] = next_var
                    next_var += 1
                value = symbols[value_str]
            output.append(format(value, "016b"))

        else:
            # C-instruction   dest=comp;jump
            dest_part = ""
            comp_part = line
            jump_part = ""

            if "=" in comp_part:
                dest_part, comp_part = comp_part.split("=", 1)
            if ";" in comp_part:
                comp_part, jump_part = comp_part.split(";", 1)

            dest_part = dest_part.strip()
            comp_part = comp_part.strip()
            jump_part = jump_part.strip()

            if comp_part not in COMP:
                print(f"ERROR: unknown comp field '{comp_part}' in '{line}'")
                sys.exit(1)
            if dest_part not in DEST:
                print(f"ERROR: unknown dest field '{dest_part}' in '{line}'")
                sys.exit(1)
            if jump_part not in JUMP:
                print(f"ERROR: unknown jump field '{jump_part}' in '{line}'")
                sys.exit(1)

            bits = "111" + COMP[comp_part] + DEST[dest_part] + JUMP[jump_part]
            output.append(bits)

    return output


def assemble(input_path):
    with open(input_path, "r") as f:
        raw = f.readlines()

    cleaned = clean(raw)
    symbols = first_pass(cleaned)
    binary_lines = second_pass(cleaned, symbols)

    base = os.path.splitext(input_path)[0]
    output_path = base + ".hack"
    with open(output_path, "w") as f:
        f.write("\n".join(binary_lines) + "\n")

    print(f"Assembled {len(binary_lines)} instructions -> {output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <file.asm>")
        sys.exit(1)
    assemble(sys.argv[1])
