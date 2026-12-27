"""Export one self-contained Agent Skill for clients with lowercase skill IDs."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "CFQManual"
PORTABLE = "cfq-manual"


# ==========================================
# Function: Package the plugin's skill without requiring a plugin host
# Method: Keep content identical except for the standalone invocation name.
#         Include the license and use fixed timestamps for reproducible ZIPs.
# ==========================================
def pack(destination):
    files = [("LICENSE", ROOT / "LICENSE")]
    for path in sorted(SKILL.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in (".pyc", ".pyo"):
            files.append((path.relative_to(SKILL).as_posix(), path))
    with ZipFile(destination, "x") as archive:
        for relative, path in files:
            data = path.read_bytes()
            if relative == "SKILL.md":
                data = data.replace(b"\nname: CFQManual\n", f"\nname: {PORTABLE}\n".encode(), 1)
            if relative == "agents/openai.yaml":
                data = data.replace(b"$CFQManual", b"$" + PORTABLE.encode())
            entry = ZipInfo(f"{PORTABLE}/{relative}")
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)


# ==========================================
# Function: Create a new standalone archive at an explicit path
# Method: Leave the installed plugin and existing files untouched.
# ==========================================
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new ZIP file, e.g. cfq-manual.zip")
    args = parser.parse_args()
    pack(args.destination)


if __name__ == "__main__":
    main()
