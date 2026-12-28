"""Generate the static rule reference from the auditor's Markdown output."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "rules.md"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if docs/rules.md is out of date")
    args = parser.parse_args(argv)
    source_path = [str(ROOT / "src")]
    if pythonpath := os.environ.get("PYTHONPATH"):
        source_path.append(pythonpath)
    markdown = subprocess.check_output(
        [sys.executable, "-m", "backtest_leak_auditor.audit_cli", "--list-rules", "--format", "markdown"],
        encoding="utf-8",
        env={**os.environ, "PYTHONPATH": os.pathsep.join(source_path)},
    )
    if args.check:
        if OUT.is_file() and OUT.read_text(encoding="utf-8") == markdown:
            return 0
        print("docs/rules.md is out of date: run python scripts/build_rules.py", file=sys.stderr)
        return 1
    OUT.write_text(markdown, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
