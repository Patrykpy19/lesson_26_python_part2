#!/usr/bin/env python3
"""Checks /zdrowie (no auth) and the first page of /uslugi (Bearer token).

The token is read from the RAPORT_TOKEN environment variable.
Exit codes: 0 success, 1 API error or unreachable, 2 missing token.
"""

import os
import sys

import requests

ADRES = "http://127.0.0.1:8099"
LIMIT_CZASU = 5  # seconds; without a timeout requests may wait forever


def main() -> int:
    token = os.getenv("RAPORT_TOKEN")
    if not token:
        print(
            "błąd: brak tokenu. Ustaw zmienną środowiskową, np.:\n"
            '  export RAPORT_TOKEN="token-testowy-123"',
            file=sys.stderr,
        )
        return 2

    try:
        zdrowie = requests.get(f"{ADRES}/zdrowie", timeout=LIMIT_CZASU)
        print(f"/zdrowie  -> kod {zdrowie.status_code}")

        uslugi = requests.get(
            f"{ADRES}/uslugi",
            headers={"Authorization": f"Bearer {token}"},
            params={"strona": 1},
            timeout=LIMIT_CZASU,
        )
        print(f"/uslugi   -> kod {uslugi.status_code}")
        uslugi.raise_for_status()
    except requests.ConnectionError:
        print(f"błąd: brak połączenia z {ADRES}. Czy działa fake_api.py?", file=sys.stderr)
        return 1
    except requests.Timeout:
        print(f"błąd: API nie odpowiedziało w ciągu {LIMIT_CZASU} s", file=sys.stderr)
        return 1
    except requests.HTTPError as blad:
        # Never print the token itself; it is a secret.
        print(f"błąd: API odrzuciło zapytanie: {blad}", file=sys.stderr)
        return 1

    print(f"usług na pierwszej stronie: {len(uslugi.json()['wyniki'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
