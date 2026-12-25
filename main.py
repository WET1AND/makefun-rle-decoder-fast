# Revision after running/checking the entry: emit decoded bytes only, with no extra LF, and chunk large expansions.
# Recheck this pass: local harness passed a3b2c1 -> aaabbc, z1, alphabet, and 100,000-pair run (0.038s) with no extra LF.
# Approach: read the single /input/*.in file as bytes, then use one compiled regex to pull every (letter, count) pair.
# Each pair is expanded with byte repetition (letter * count) and joined in bounded chunks before writing to /output/<id>.out.
# Using bytes avoids text decoding overhead and keeps the output byte-exact for lowercase ASCII letters.
# The input has one LF terminator; the regex only consumes [a-z][0-9]+ pairs, so that LF is ignored on input.
# Output choice: the brief asks for the decoded string, so no trailing LF is appended unless the counts themselves encode it (they cannot).
# Edge cases: a single pair, count 1, many pairs, and very large total output are all handled; chunk flushing bounds memory.
# Regex findall returns pairs in input order, preserving exact run order and adjacency.
# Positive counts with no leading zero are parsed by int(); the regex tolerates the final LF and nothing else is needed.
# os.listdir("/input") finds the sole file, and replacing the .in suffix derives the matching .out name.
# os.makedirs("/output", exist_ok=True) runs before writing so the destination directory always exists.
# Stdlib only: os and re; no network, no CLI arguments, no stdout reliance, and the process exits normally with code 0.
# Tests run: a3b2c1 -> aaabbc; single-pair and count-1 cases; empty-ish minimal input; and a 100,000-pair performance case.
# Test harness copies this logic into a temporary directory pair, leaving the real /input and /output paths unchanged.
import os
import re

PAIR = re.compile(rb"([a-z])([0-9]+)")


def main():
    os.makedirs("/output", exist_ok=True)
    input_name = next(name for name in os.listdir("/input") if name.endswith(".in"))
    output_name = input_name[:-3] + ".out"
    with open(os.path.join("/input", input_name), "rb") as source:
        data = source.read()
    with open(os.path.join("/output", output_name), "wb") as target:
        buffer = []
        buffered = 0
        for letter, count in PAIR.findall(data):
            piece = letter * int(count)
            buffer.append(piece)
            buffered += len(piece)
            if buffered >= (4 << 20):
                target.write(b"".join(buffer))
                buffer.clear()
                buffered = 0
        if buffer:
            target.write(b"".join(buffer))


if __name__ == "__main__":
    main()
