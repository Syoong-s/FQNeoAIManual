"""Read the bundled Fourier Quad defaults or convert main stages to prime products."""

import argparse
import difflib
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


# ==========================================
# Function: Match one control using its INI or C++ spelling
# Method: Ignore separators and case for search only. Keep the exact spelling
#         for output and allow section or namespace qualification.
# ==========================================
def normalize(name):
    return re.sub(r"[\s_.:\[\]-]", "", name).lower()


# ==========================================
# Function: Resolve controls without guessing between duplicate names
# Method: Index each TSV row once per distinct alias. Return every exact
#         match. Use fragments and spelling hints only for unknown controls.
# ==========================================
def lookup(names):
    index = {}
    controls = []
    labels = {"build": "rebuild", "fixed": "fixed", "derived": "derived", "unused": "unused"}
    rows = (ROOT / "references/parameters.tsv").read_text(encoding="utf-8").splitlines()
    for line in rows[1:]:
        setting, value, header, symbol, page, meaning = line.split("\t")
        value = value or "(empty list)"
        aliases = [symbol, symbol.split("::")[-1]]
        if setting.startswith("["):
            aliases.extend([setting, setting.split(".")[-1]])
            location = "INI " + setting
        else:
            location = labels[setting]
        controls.append(aliases[-1])
        result = f"{location} | default {value} | config/{header} {symbol} | {meaning} | {page}"
        for alias in {normalize(name) for name in aliases}:
            index.setdefault(alias, []).append((result, aliases[-1]))

    ok = True
    for name in names:
        key = normalize(name)
        if key in index:
            for result, _ in index[key]:
                print(result)
        else:
            ok = False
            # A short term such as SIP can identify a key without being a valid INI name.
            hints = [label for label in controls if len(key) >= 3 and key in normalize(label)]
            if not hints:
                close = difflib.get_close_matches(key, index, n=1, cutoff=0.75)
                hints = [label for k in close for _, label in index[k]]
            suggestions = ", ".join(list(dict.fromkeys(hints))[:3])
            hint = f". Check {suggestions}" if suggestions else ""
            print(f"Unknown setting {name!r}{hint}", file=sys.stderr)
    return ok


# ==========================================
# Function: Encode or decode process_stage using the entry page
# Method: Apply the binary's divisibility test and its same-run 9+10 guard.
#         Always show the actual selected stages in execution order.
# ==========================================
def stages(requested, product):
    rows = {}
    for line in (ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines():
        if re.match(r"^\|\s*\d+\s*\|", line):
            number, prime, work, source, page = map(str.strip, line.strip("|").split("|"))
            rows[int(number)] = (int(prime), work, source, page)
    if requested is not None:
        if not set(requested).issubset(rows):
            raise ValueError("Use main stage numbers 1 through 10")
        product = math.prod(rows[n][0] for n in set(requested))
    if not 0 < product < 2**63:
        raise ValueError("process_stage must be a positive signed 64-bit integer")
    selected = [n for n, row in rows.items() if product % row[0] == 0]
    if 10 in selected and 9 not in selected:
        raise ValueError("Stage 10 needs Stage 9 in the same run. Include factor 23 (9+10 = 667)")
    if not selected:
        raise ValueError("This value selects no main stage")
    print(f"[process]\nrun_process_main = true\n[lensing]\nprocess_stage = {product}")
    for number in selected:
        prime, work, source, page = rows[number]
        print(f"# S{number} ({prime}) {work} | {source}.cpp | {page}")
    if 4 in selected:
        print("# S4 is skipped for ext_psf=1.")
    if product != math.prod(rows[n][0] for n in selected):
        print("# Repeated or unknown factors select no additional stages.")


# ==========================================
# Function: Dispatch read-only manual queries
# Method: Keep setting names and the two stage operations mutually exclusive.
# ==========================================
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="INI keys or C++ symbols")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--stages", type=int, nargs="+", help="stage numbers, e.g. 3 4 5")
    modes.add_argument("--decode", type=int, help="a process_stage product")
    args = parser.parse_args()
    if args.stages is None and args.decode is None:
        if not args.names:
            parser.error("provide setting names, --stages or --decode")
        return 0 if lookup(args.names) else 1
    if args.names:
        parser.error("query settings separately from stages")
    try:
        stages(args.stages, args.decode)
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
