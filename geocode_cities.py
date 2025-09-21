#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Geocode Polish cities (city + voivodeship) to latitude/longitude using Nominatim (OpenStreetMap).

Usage:
    python geocode_cities.py --input miasta_clean_headers.csv --output miasta_geocoded.csv --rate 1.0

Requirements:
    pip install pandas geopy tqdm
Note:
    Be nice to the API. Default rate limit is 1 request/second.
"""

import argparse
import time
import re
import pandas as pd
from pathlib import Path

def norm(s: str) -> str:
    s = s.replace("\ufeff", "")
    s = s.strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = (s.replace("wojewÃ³dztwa", "województwa")
           .replace("wojewodztwa", "województwa")
           .replace("wojewÃ³dztwo", "województwo")
           .replace("wojewodztwo", "województwo"))
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="miasta_clean_headers.csv")
    ap.add_argument("--output", default="miasta_geocoded.csv")
    ap.add_argument("--rate", type=float, default=1.0, help="minimal delay between requests in seconds")
    ap.add_argument("--checkpoint", default="miasta_checkpoint.csv", help="checkpoint file to resume progress")
    args = ap.parse_args()

    try:
        from geopy.geocoders import Nominatim
        from geopy.extra.rate_limiter import RateLimiter
    except Exception as e:
        raise SystemExit("Missing dependencies. Run: pip install geopy pandas tqdm\n" + str(e))

    # Read input
    # Try robust reading
    read_ok = False
    trials = [
        dict(sep=None, engine="python", encoding="utf-8-sig"),
        dict(sep=None, engine="python", encoding="utf-8"),
        dict(sep=";", encoding="utf-8-sig"),
        dict(sep=",", encoding="utf-8-sig"),
    ]
    for kwargs in trials:
        try:
            df = pd.read_csv(args.input, **kwargs)
            read_ok = True
            break
        except Exception:
            pass
    if not read_ok:
        raise SystemExit("Cannot read input CSV. Try saving as UTF-8 and check separators.")

    # Detect standard columns
    orig_cols = list(df.columns)
    norm_cols = [norm(c) for c in orig_cols]
    rev = {n:o for n,o in zip(norm_cols, orig_cols)}

    def pick(keys, fallback_contains=None):
        for k in keys:
            if k in rev: return rev[k]
        if fallback_contains:
            for n in norm_cols:
                if fallback_contains in n: return rev[n]
        return None

    city_col = pick(["city", "nazwa miasta", "miasto", "miejscowość", "miejscowosc"], fallback_contains="miasto")
    voiv_col = pick(["voivodeship", "nazwa województwa", "województwo", "woj."], fallback_contains="wojew")

    if city_col is None or voiv_col is None:
        raise SystemExit(f"Required columns not found. Detected columns: {orig_cols}")

    df = df.rename(columns={city_col: "city", voiv_col: "voivodeship"})

    geolocator = Nominatim(user_agent="pl-geocoder")
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=max(0.1, args.rate))

    # Resume from checkpoint if exists
    out_path = Path(args.output)
    ckpt_path = Path(args.checkpoint)
    if out_path.exists():
        out_df = pd.read_csv(out_path)
    else:
        out_df = pd.DataFrame(columns=list(df.columns) + ["latitude", "longitude"])

    processed = set()
    if not out_df.empty:
        # Identify processed rows by city+voivodeship
        for _, r in out_df.iterrows():
            processed.add((str(r.get("city","")), str(r.get("voivodeship",""))))

    from tqdm import tqdm

    rows = []
    for _, row in tqdm(df.iterrows(), total=len(df)):
        key = (str(row["city"]), str(row["voivodeship"]))
        if key in processed:
            continue

        query = f"{row['city']}, {row['voivodeship']}, Poland"
        try:
            loc = geocode(query, country_codes="pl", addressdetails=False)
            if not loc:
                loc = geocode(f"{row['city']}, Poland", country_codes="pl", addressdetails=False)
            lat, lon = (loc.latitude, loc.longitude) if loc else (None, None)
        except Exception:
            lat, lon = (None, None)

        new_row = row.to_dict()
        new_row["latitude"] = lat
        new_row["longitude"] = lon
        rows.append(new_row)

        # Periodic checkpoint
        if len(rows) % 50 == 0:
            chunk = pd.DataFrame(rows)
            out_df = pd.concat([out_df, chunk], ignore_index=True)
            out_df.to_csv(out_path, index=False)
            ckpt_path.write_text(f"last_saved: {time.time()}")
            rows = []

        # Be nice to API: extra sleep if user sets rate < 1
        if args.rate < 1.0:
            time.sleep(1.0 - args.rate)

    # Save the remainder
    if rows:
        chunk = pd.DataFrame(rows)
        out_df = pd.concat([out_df, chunk], ignore_index=True)

    out_df.to_csv(out_path, index=False)
    print(f"Saved: {out_path}")

if __name__ == "__main__":
    main()
