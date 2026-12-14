import datetime
import json
import os
import re
import urllib.request

STATE_MAP = {
    "ALABAMA": "AL", "ARIZONA": "AZ", "ARKANSAS": "AR", "CALIFORNIA": "CA",
    "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE", "FLORIDA": "FL",
    "GEORGIA": "GA", "IDAHO": "ID", "ILLINOIS": "IL", "INDIANA": "IN",
    "IOWA": "IA", "KANSAS": "KS", "KENTUCKY": "KY", "LOUISIANA": "LA",
    "MAINE": "ME", "MARYLAND": "MD", "MASSACHUSETTS": "MA", "MICHIGAN": "MI",
    "MINNESOTA": "MN", "MISSISSIPPI": "MS", "MISSOURI": "MO", "MONTANA": "MT",
    "NEBRASKA": "NE", "NEVADA": "NV", "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ",
    "NEW MEXICO": "NM", "NEW YORK": "NY", "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND",
    "OHIO": "OH", "OKLAHOMA": "OK", "OREGON": "OR", "PENNSYLVANIA": "PA",
    "RHODE ISLAND": "RI", "SOUTH CAROLINA": "SC", "SOUTH DAKOTA": "SD",
    "TENNESSEE": "TN", "TEXAS": "TX", "UTAH": "UT", "VERMONT": "VT",
    "VIRGINIA": "VA", "WASHINGTON": "WA", "WEST VIRGINIA": "WV",
    "WISCONSIN": "WI", "WYOMING": "WY"
}

now = datetime.datetime.now(datetime.timezone.utc)
quarter = f"{now.year}-Q{(now.month - 1) // 3 + 1}"

req = urllib.request.Request(
    "https://www.iftach.org/taxmatrix4/Taxmatrix.php",
    headers={"User-Agent": "Mozilla/5.0"}
)
html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

rates = {}
for state_name, code in STATE_MAP.items():
    pattern = rf"{state_name}\s*\({code}\).*?</tr>"
    match = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
    if match:
        nums = re.findall(r"\b\d+\.\d{4}\b", match.group(0))
        if len(nums) >= 2:
            rates[code] = float(nums[1])
        elif len(nums) == 1:
            rates[code] = float(nums[0])

if len(rates) >= 40:
    existing_quarters = {}
    if os.path.exists("ifta_rates.json"):
        with open("ifta_rates.json", "r") as f:
            old_data = json.load(f)
            existing_quarters = old_data.get("quarters", {})

    existing_quarters[quarter] = dict(sorted(rates.items()))

    payload = {
        "updatedAt": now.strftime("%Y-%m-%d"),
        "source": "iftach.org",
        "quarters": existing_quarters
    }
    with open("ifta_rates.json", "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved {len(rates)} jurisdictions for {quarter}")
else:
    raise RuntimeError("Failed to parse enough jurisdictions from iftach.org")
