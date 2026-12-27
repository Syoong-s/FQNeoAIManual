"""Exercise both skill packages, optionally checking against cpp_Standard."""

import argparse
import configparser
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/CFQManual"


# ==========================================
# Function: Run the installed interface from outside its working directory
# Method: Capture output to exercise normal lookup, ambiguous and invalid input.
# ==========================================
def query(skill, *args, success=True):
    result = subprocess.run([sys.executable, "-B", str(skill / "scripts/lookup.py"), *args],
                            cwd=skill.parent, capture_output=True, text=True)
    assert (result.returncode == 0) == success, (args, result.stdout, result.stderr)
    return result.stdout if success else result.stderr


# ==========================================
# Function: Verify the task map and saved settings
# Method: Request every qualified symbol in order and compare the page,
#         default and edit location emitted by the public command.
# ==========================================
def check_index():
    entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    lines = (SKILL / "references/parameters.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines[1:]]
    symbols = [row[3] for row in rows]
    assert len(symbols) == len(set(symbols)) == 320
    assert sum(row[0].startswith("[") for row in rows) == 74
    answers = query(SKILL, *symbols).splitlines()
    assert len(answers) == len(rows)
    for row, answer in zip(rows, answers):
        setting, default, header, symbol, page, meaning = row
        assert page in entry and (SKILL / "references" / page).is_file(), page
        assert all((setting, header, symbol, page, meaning)), symbol
        assert bool(default) == (setting != "[extcat].filename_tokens"), symbol
        assert all(text in answer for text in row[1:]), symbol
        if setting.startswith("["):
            assert "INI " + setting in answer, setting
        else:
            assert setting in {"build", "derived", "fixed", "unused"}, setting
    assert "rebuild | default 2" in query(SKILL, "NstampType")
    assert query(SKILL, "ProjectedSigmaTau") == query(SKILL, "[lensing].projected_sigma_tau")
    assert query(SKILL, "chi2_thresh").count("rebuild") == 2
    for term, canonical in [("psf_group_type", "PsfGroupingType"),
                            ("SIP", "astrometry_use_sip"), ("tau", "projected_sigma_tau")]:
        hint = query(SKILL, term, success=False)
        assert "Unknown setting" in hint and canonical in hint, hint
    return rows


# ==========================================
# Function: Check common runs and the same-invocation requirement
# Method: Reparse the emitted INI and round-trip valid prime products.
# ==========================================
def check_stages(skill):
    for stages, product in [("3 4 5", 385), ("8", 19), ("9 10", 667),
                            ("1 2 3 4 5 6 7 9 10", 340510170),
                            ("1 2 3 4 5 6 7 8 9 10", 6469693230)]:
        ini = query(skill, "--stages", *stages.split())
        cfg = configparser.ConfigParser()
        cfg.read_string(ini)
        assert cfg.getboolean("process", "run_process_main")
        assert cfg.getint("lensing", "process_stage") == product
        assert query(skill, "--decode", str(product)) == ini
        assert re.findall(r"^# S(\d+) \(", ini, re.M) == stages.split()
    for value in ("0", "29", str(2**63)):
        query(skill, "--decode", value, success=False)
    query(skill, "--stages", "10", success=False)


# ==========================================
# Function: Verify the standalone package in isolation
# Method: Extract the generated ZIP, check identity and exercise the same
#         parameter query and stage behavior without the plugin tree.
# ==========================================
def check_portable():
    with tempfile.TemporaryDirectory() as td:
        destination = Path(td) / "skill.zip"
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/pack_skill.py"),
                        str(destination)], check=True, cwd=td)
        with ZipFile(destination) as archive:
            assert all(name.startswith("cfq-manual/") for name in archive.namelist())
            archive.extractall(td)
        skill = Path(td) / "cfq-manual"
        assert "\nname: cfq-manual\n" in (skill / "SKILL.md").read_text(encoding="utf-8")
        assert "$cfq-manual" in (skill / "agents/openai.yaml").read_text(encoding="utf-8")
        assert query(skill, "PsfGroupingType") == query(SKILL, "PsfGroupingType")
        check_stages(skill)


# ==========================================
# Function: Detect interface changes in a supplied C++ checkout
# Method: Compare the example INI, parser keys and qualified header symbols.
#         Check literal defaults where the header provides a simple scalar.
# ==========================================
def check_cpp(cpp, rows):
    keys = set()
    for line in (cpp / "pipeline.example.ini").read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            section = line.strip()
        match = re.match(r"^# (\w+) =", line)
        if match:
            keys.add(section + "." + match[1])
    documented = {row[0] for row in rows if row[0].startswith("[")}
    assert keys == documented, keys ^ documented

    implementation = (cpp / "src/RuntimeConfig.cpp").read_text(encoding="utf-8")
    parsed = set()
    for line in implementation.splitlines():
        match = re.search(r'section=="(\w+)"', line)
        if match:
            section = "[" + match[1] + "]"
        for key in re.findall(r'key=="(\w+)"', line):
            parsed.add(section + "." + key)
    aliases = {"[lensing].detectionsigmatype", "[lensing].projectedsigmatau"}
    assert parsed == keys | aliases, parsed ^ (keys | aliases)

    declared = {}
    for path in (cpp / "config").glob("*.hpp"):
        body = re.sub(r"//.*", "", path.read_text(encoding="utf-8"))
        for ns, block in re.findall(r"namespace (\w+)\s*\{(.*?)(?=namespace |\Z)", body, re.S):
            for key, value in re.findall(
                    r"^\s*(?:inline )?(?:constexpr |const )[^;\n]+?\b(\w+)(?:\[\])?\s*=\s*([^;]+);",
                    block, re.M):
                declared[(path.name, ns + "::" + key)] = value.strip()
    expected = {(row[2], row[3]) for row in rows}
    assert declared.keys() == expected, declared.keys() ^ expected
    for _, default, header, symbol, _, _ in rows:
        raw = declared[(header, symbol)]
        if re.fullmatch(r"-?\d+(?:\.\d+)?(?:e[+-]?\d+)?", raw):
            assert abs(float(raw) - float(default)) <= 1e-12, (symbol, raw, default)
        elif raw in ("true", "false") or raw.startswith('"'):
            assert (raw.strip('"') or '""') == default, (symbol, raw, default)


# ==========================================
# Function: Run offline checks and optional version alignment
# Method: Only a maintainer with the C++ checkout needs --cpp-standard.
# ==========================================
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpp-standard", type=Path)
    args = parser.parse_args()
    rows = check_index()
    check_stages(SKILL)
    check_portable()
    if args.cpp_standard:
        check_cpp(args.cpp_standard, rows)
        print("C++ settings and symbol inventory verified")
    print("Plugin and portable queries passed")


if __name__ == "__main__":
    main()
