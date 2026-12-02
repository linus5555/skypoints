"""Standardize raw per-source rows into the common staging shape.

Pure pandas functions that reuse the tested date parser. Derived columns
(age, stale_member) are left for a later step.
"""

import pandas as pd
from skypoints.dates import parse_date

# the columns each standardized frame produces, in staging order (minus derived)
STAGING_COLUMNS = [
    "source_country", "source_member_id", "member_name",
    "tier_code", "account_type",
    "date_of_birth", "enrollment_date", "flight_date",
    "source_file", "load_ts",
]


def map_account_type(value):
    """Map India's I/C code to a readable label, or None."""
    if value is None:
        return None
    return {"I": "Individual", "C": "Corporate"}.get(str(value).strip().upper())


def standardize_aus(raw):
    raw = raw.reset_index(drop=True)
    n = len(raw)
    return pd.DataFrame({
        "source_country":   ["AUS"] * n,
        "source_member_id": raw["unique_id"].str.strip(),
        "member_name":      raw["member_name"].str.strip(),
        "tier_code":        raw["tier_type"].str.strip().str.upper(),
        "account_type":     [None] * n,
        "date_of_birth":    [parse_date(v, "iso") for v in raw["date_of_birth"]],
        "enrollment_date":  [parse_date(v, "iso") for v in raw["date_of_enrollment"]],
        "flight_date":      [parse_date(v, "iso") for v in raw["date_of_flight"]],
        "source_file":      raw["source_file"],
        "load_ts":          raw["load_ts"],
    })[STAGING_COLUMNS]


def standardize_usa(raw):
    raw = raw.reset_index(drop=True)
    n = len(raw)
    return pd.DataFrame({
        "source_country":   ["USA"] * n,
        "source_member_id": raw["id"].str.strip(),
        "member_name":      raw["name"].str.strip(),
        "tier_code":        raw["tier_code"].str.strip().str.upper(),
        "account_type":     [None] * n,
        "date_of_birth":    [None] * n,
        "enrollment_date":  [parse_date(v, "us_mmddyyyy") for v in raw["enrollment_date"]],
        "flight_date":      [parse_date(v, "us_mmddyyyy") for v in raw["flight_date"]],
        "source_file":      raw["source_file"],
        "load_ts":          raw["load_ts"],
    })[STAGING_COLUMNS]


def standardize_ind(raw):
    raw = raw.reset_index(drop=True)
    n = len(raw)
    return pd.DataFrame({
        "source_country":   ["IND"] * n,
        "source_member_id": raw["id"].str.strip(),
        "member_name":      raw["name"].str.strip(),
        "tier_code":        raw["tier_code"].str.strip().str.upper(),
        "account_type":     [map_account_type(v) for v in raw["individual_or_corporate"]],
        "date_of_birth":    [parse_date(v, "iso") for v in raw["dob"]],
        "enrollment_date":  [parse_date(v, "iso") for v in raw["enrollment_date"]],
        "flight_date":      [parse_date(v, "iso") for v in raw["flight_date"]],
        "source_file":      raw["source_file"],
        "load_ts":          raw["load_ts"],
    })[STAGING_COLUMNS]