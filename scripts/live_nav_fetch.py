"""
live_nav_fetch.py

Day 1 - Task 4 & Task 5: pull live NAV history from the public mfapi.in
API and save each scheme to its own raw CSV in data/raw/.

Task 4 fetches a single fund (HDFC Top 100, AMFI code 125497).
Task 5 fetches five named schemes by AMFI code, one CSV per scheme:
    - 119551
    - 120503
    - 118632  (Nippon Large Cap, per project brief)
    - 119092  (Axis Bluechip, per project brief)
    - 120841  (Kotak Bluechip, per project brief)

Note: mfapi.in scheme codes are looked up live against AMFI's actual
registry, so the fund name returned by the API for a given code is
whatever AMFI has on file for it today -- it may not exactly match the
label used for that code in the project brief's example table. This
script always saves the *actual* scheme_name returned by the API alongside
the requested code, so the output is self-documenting regardless.

This script requires internet access and is NOT part of the automated
pipeline (run_pipeline.py) -- run manually when you want to refresh the
live-fetched files.

Run from project root: python scripts/live_nav_fetch.py
"""

import os
import time
import requests
import pandas as pd

RAW_DIR = "data/raw"

# Task 4: single fund
SINGLE_FUND_CODE = 125497  # HDFC Top 100
SINGLE_FUND_OUTPUT = f"{RAW_DIR}/hdfc_top100_live_nav.csv"

# Task 5: five named schemes from the project brief
FIVE_SCHEMES = {
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip",
}


def fetch_scheme_nav(scheme_code, timeout=15):
    """Fetch full NAV history JSON for one scheme_code from mfapi.in."""
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def save_scheme_csv(payload, output_path):
    """Convert an mfapi.in payload to a CSV with scheme metadata + NAV history."""
    meta = payload.get("meta", {})
    df = pd.DataFrame(payload["data"])
    df["amfi_code"] = meta.get("scheme_code")
    df["scheme_name"] = meta.get("scheme_name")
    df["fund_house"] = meta.get("fund_house")
    df = df[["amfi_code", "scheme_name", "fund_house", "date", "nav"]]
    df.to_csv(output_path, index=False)
    return df, meta


def fetch_single_fund():
    """Task 4: fetch and save HDFC Top 100 (AMFI code 125497)."""
    print(f"\n--- Task 4: fetching single fund (AMFI code {SINGLE_FUND_CODE}) ---")
    try:
        payload = fetch_scheme_nav(SINGLE_FUND_CODE)
    except requests.RequestException as exc:
        print(f"  FAILED: {exc}")
        return
    df, meta = save_scheme_csv(payload, SINGLE_FUND_OUTPUT)
    print(f"  {meta.get('scheme_name')} ({meta.get('fund_house')})")
    print(f"  Saved {len(df)} rows -> {SINGLE_FUND_OUTPUT}")


def fetch_five_schemes():
    """Task 5: fetch and save the 5 named schemes, one CSV per scheme."""
    print(f"\n--- Task 5: fetching {len(FIVE_SCHEMES)} named schemes ---")
    os.makedirs(RAW_DIR, exist_ok=True)

    for code, label in FIVE_SCHEMES.items():
        output_path = f"{RAW_DIR}/{label}_live_nav.csv"
        print(f"\n  Fetching AMFI code {code} ({label})...")
        try:
            payload = fetch_scheme_nav(code)
        except requests.RequestException as exc:
            print(f"    FAILED: {exc}")
            continue

        df, meta = save_scheme_csv(payload, output_path)
        print(f"    {meta.get('scheme_name')} ({meta.get('fund_house')})")
        print(f"    Saved {len(df)} rows -> {output_path}")

        time.sleep(0.5)  # be polite to the free public API


def main():
    fetch_single_fund()
    fetch_five_schemes()
    print("\nDone. 6 raw NAV CSVs should now be in data/raw/ "
          "(1 from Task 4 + 5 from Task 5).")


if __name__ == "__main__":
    main()
