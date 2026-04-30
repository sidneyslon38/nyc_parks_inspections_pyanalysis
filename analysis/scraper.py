"""
NYC Community District Income Scraper
--------------------------------------
Fetches Median and Mean household income for all 59 NYC Community Districts
from the NYC Population FactFinder API and saves to a CSV.

Usage:
    pip install requests
    python scrape_nyc_cd_income.py
"""

import time
import csv
from pathlib import Path

import requests

# All 59 NYC Community Districts
# Format: BoroPrefix + 2-digit CD number
# Bronx=BX (1-12), Brooklyn=BK (1-18), Manhattan=MN (1-12),
# Queens=QN (1-14), Staten Island=SI (1-3)
COMMUNITY_DISTRICTS = (
    [f"BX{str(i).zfill(2)}" for i in range(1, 13)] +  # Bronx: BX01–BX12
    [f"BK{str(i).zfill(2)}" for i in range(1, 19)] +  # Brooklyn: BK01–BK18
    [f"MN{str(i).zfill(2)}" for i in range(1, 13)] +  # Manhattan: MN01–MN12
    [f"QN{str(i).zfill(2)}" for i in range(1, 15)] +  # Queens: QN01–QN14
    [f"SI{str(i).zfill(2)}" for i in range(1, 4)]     # Staten Island: SI01–SI03
)

BOROUGH_NAMES = {
    "BX": "Bronx",
    "BK": "Brooklyn",
    "MN": "Manhattan",
    "QN": "Queens",
    "SI": "Staten Island",
}

# Variables to extract (from ACS Income & Benefits topic)
TARGET_VARIABLES = {
    "mdhhinc": "Median household income (dollars)",
    "mnhhinc": "Mean household income (dollars)",
}

BASE_URL = "https://factfinder-api.herokuapp.com/survey/acs/districts/{geoid}?compareTo=1"


def fetch_cd_data(geoid: str) -> list[dict]:
    """Fetch ACS survey data for a single Community District."""
    response = requests.get(BASE_URL.format(geoid=geoid), timeout=30)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, list):
        raise ValueError(f"Unexpected response type for {geoid}: {type(data).__name__}")
    return data


def extract_income_fields(data: list[dict]) -> dict[str, object]:
    """Extract median and mean household income from the API response array."""
    result: dict[str, object] = {}
    for item in data:
        var = str(item.get("variable", "")).lower()
        if var in TARGET_VARIABLES:
            col_name = TARGET_VARIABLES[var]
            result[col_name] = item.get("sum")
    return result


def main():
    output_file = Path(__file__).resolve().parent.parent / "output" / "nyc_cd_household_income.csv"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "community_district_id",
        "borough",
        "cd_number",
        "Median household income (dollars)",
        "Mean household income (dollars)",
    ]

    rows = []
    errors = []

    for geoid in COMMUNITY_DISTRICTS:
        boro_code = geoid[:2]
        cd_num = int(geoid[2:])
        borough = BOROUGH_NAMES.get(boro_code, boro_code)

        print(f"Fetching {geoid} ({borough} CD {cd_num})...", end=" ")
        try:
            data = fetch_cd_data(geoid)
            income = extract_income_fields(data)
            row = {
                "community_district_id": geoid,
                "borough": borough,
                "cd_number": cd_num,
                **income,
            }
            rows.append(row)
            print(
                f"✓ median={income.get('Median household income (dollars)', 'N/A')} "
                f"mean={income.get('Mean household income (dollars)', 'N/A')}"
            )

        except Exception as e:
            print(f"Error: {e}")
            errors.append(geoid)

        time.sleep(0.2)

    # Write CSV
    with output_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    print(f"\n✅ Done! {len(rows)} districts written to '{output_file}'")
    if errors:
        print(f"⚠  Failed for: {errors}")


if __name__ == "__main__":
    main()
    raise SystemExit(0)
"""
NYC Community District Income Scraper
--------------------------------------
Fetches Median and Mean household income for all 59 NYC Community Districts
from the NYC Population FactFinder API and saves to a CSV.

Usage:
    pip install requests
    python scrape_nyc_cd_income.py
"""

import time
import csv
import json
import requests

# All 59 NYC Community Districts
# Format: BoroPrefix + 2-digit CD number
# Bronx=BX (1-12), Brooklyn=BK (1-18), Manhattan=MN (1-12),
# Queens=QN (1-14), Staten Island=SI (1-3)
COMMUNITY_DISTRICTS = (
    [f"BX{str(i).zfill(2)}" for i in range(1, 13)] +  # Bronx: BX01–BX12
    [f"BK{str(i).zfill(2)}" for i in range(1, 19)] +  # Brooklyn: BK01–BK18
    [f"MN{str(i).zfill(2)}" for i in range(1, 13)] +  # Manhattan: MN01–MN12
    [f"QN{str(i).zfill(2)}" for i in range(1, 15)] +  # Queens: QN01–QN14
    [f"SI{str(i).zfill(2)}" for i in range(1, 4)]     # Staten Island: SI01–SI03
)

BOROUGH_NAMES = {
    "BX": "Bronx",
    "BK": "Brooklyn",
    "MN": "Manhattan",
    "QN": "Queens",
    "SI": "Staten Island",
}

# Variables to extract (from ACS Income & Benefits topic)
TARGET_VARIABLES = {
    "mdhhincme": "Median household income (dollars)",
    "mnhhincme": "Mean household income (dollars)",
}

BASE_URL = "https://popfactfinder.planning.nyc.gov/api/1/survey/acs/cdtas/{geoid}?compareTo=0"


def fetch_cd_data(geoid: str) -> dict:
    """Fetch ACS survey data for a single Community District."""
    url = BASE_URL.format(geoid=geoid)
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.json()


def extract_income_fields(data: list) -> dict:
    """Extract median and mean household income from the API response array."""
    result = {}
    for item in data:
        var = item.get("variable", "").lower()
        if var in TARGET_VARIABLES:
            col_name = TARGET_VARIABLES[var]
            result[col_name] = item.get("sum")  # 'sum' holds the estimate value
    return result


def main():
    output_file = "nyc_cd_household_income.csv"
    fieldnames = [
        "community_district_id",
        "borough",
        "cd_number",
        "Median household income (dollars)",
        "Mean household income (dollars)",
    ]

    rows = []
    errors = []

    for geoid in COMMUNITY_DISTRICTS:
        boro_code = geoid[:2]
        cd_num = int(geoid[2:])
        borough = BOROUGH_NAMES.get(boro_code, boro_code)

        print(f"Fetching {geoid} ({borough} CD {cd_num})...", end=" ")
        try:
            data = fetch_cd_data(geoid)
            if not isinstance(data, list):
                print(f"Unexpected response: {str(data)[:100]}")
                errors.append(geoid)
                continue

            income = extract_income_fields(data)
            row = {
                "community_district_id": geoid,
                "borough": borough,
                "cd_number": cd_num,
                **income,
            }
            rows.append(row)
            print(f"✓  median=${income.get('Median household income (dollars)', 'N/A'):,}  mean=${income.get('Mean household income (dollars)', 'N/A'):,}"
                  if income else "⚠ income fields not found")

        except requests.HTTPError as e:
            print(f"HTTP error: {e}")
            errors.append(geoid)
        except Exception as e:
            print(f"Error: {e}")
            errors.append(geoid)

        time.sleep(0.3)  # Be polite — small delay between requests

    # Write CSV
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    print(f"\n✅ Done! {len(rows)} districts written to '{output_file}'")
    if errors:
        print(f"⚠  Failed for: {errors}")


if __name__ == "__main__":
    main()