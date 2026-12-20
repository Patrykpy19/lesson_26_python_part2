#!/usr/bin/env python3
"""Converts a YAML file to JSON saved next to the original.

Exit codes: 0 success, 2 missing file or invalid YAML.
"""

import argparse
import json
import sys
from pathlib import Path

import yaml


def zbuduj_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="konwertuj",
        description="Konwertuje plik YAML na JSON zapisany obok oryginału.",
    )
    parser.add_argument("plik", type=Path, help="ścieżka do pliku YAML")
    return parser


def main(argumenty: list[str] | None = None) -> int:
    opcje = zbuduj_parser().parse_args(argumenty)
    zrodlo: Path = opcje.plik

    if not zrodlo.is_file():
        print(f"błąd: nie ma takiego pliku: {zrodlo}", file=sys.stderr)
        return 2

    try:
        # Never yaml.load(): it can execute arbitrary code embedded in the file.
        dane = yaml.safe_load(zrodlo.read_text(encoding="utf-8"))
    except yaml.YAMLError as blad:
        print(f"błąd: niepoprawny YAML w {zrodlo}: {blad}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"błąd: {zrodlo} nie jest plikiem tekstowym UTF-8", file=sys.stderr)
        return 2

    cel = zrodlo.with_suffix(".json")
    # ensure_ascii=False keeps non-ASCII characters readable instead of \u escapes.
    tekst = json.dumps(dane, indent=2, sort_keys=True, ensure_ascii=False)
    cel.write_text(tekst + "\n", encoding="utf-8")

    print(f"zapisano {cel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
