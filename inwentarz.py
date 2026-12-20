#!/usr/bin/env python3
"""Lists the five largest *.conf files under /etc with size (KB) and permissions."""

import sys
from pathlib import Path

KATALOG = Path("/etc")


def znajdz_pliki_conf(katalog: Path) -> list[tuple[Path, int, str]]:
    """Return (path, size in bytes, permissions) for every readable *.conf file."""
    wyniki: list[tuple[Path, int, str]] = []
    pominiete = 0

    # Iterate manually: rglob itself may raise PermissionError on unreadable dirs.
    iterator = katalog.rglob("*.conf")
    while True:
        try:
            sciezka = next(iterator)
        except StopIteration:
            break
        except PermissionError:
            pominiete += 1
            continue

        try:
            if not sciezka.is_file():
                continue
            info = sciezka.stat()
        except PermissionError:
            pominiete += 1
            continue

        wyniki.append((sciezka, info.st_size, oct(info.st_mode)[-3:]))

    if pominiete:
        print(f"pominięto {pominiete} miejsc bez prawa dostępu", file=sys.stderr)
    return wyniki


def main() -> int:
    pliki = znajdz_pliki_conf(KATALOG)
    # Diagnostics go to stderr so stdout holds exactly the five result lines.
    print(f"plików .conf w {KATALOG}: {len(pliki)}", file=sys.stderr)

    najwieksze = sorted(pliki, key=lambda p: p[1], reverse=True)[:5]
    for sciezka, rozmiar, prawa in najwieksze:
        print(f"{rozmiar / 1024:8.1f} KB  {prawa}  {sciezka}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
