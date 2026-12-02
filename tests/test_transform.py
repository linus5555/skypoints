from datetime import date
import pandas as pd
from skypoints.transform import standardize_usa, standardize_aus, standardize_ind


def test_usa_parses_integer_dates_and_has_no_dob():
    raw = pd.DataFrame({
        "id": ["1"], "name": ["Sam"], "tier_code": ["plt"],
        "enrollment_date": ["6152022"],   # 06/15/2022
        "flight_date": ["8202022"],       # 08/20/2022
        "source_file": ["USA.xlsx"], "load_ts": [pd.NaT],
    })
    row = standardize_usa(raw).iloc[0]
    assert row["source_country"] == "USA"
    assert row["tier_code"] == "PLT"                    # uppercased
    assert row["enrollment_date"] == date(2022, 6, 15)
    assert row["flight_date"] == date(2022, 8, 20)
    assert pd.isna(row["date_of_birth"])                # USA has no DOB


def test_aus_invalid_enrollment_becomes_none():
    raw = pd.DataFrame({
        "unique_id": ["2"], "member_name": ["Jonnathan"], "tier_type": ["GLD"],
        "date_of_birth": ["1997-12-13"],
        "date_of_enrollment": ["2021-13-13"],           # invalid
        "date_of_flight": ["2022-01-05"],
        "source_file": ["AUS.csv"], "load_ts": [pd.NaT],
    })
    row = standardize_aus(raw).iloc[0]
    assert pd.isna(row["enrollment_date"])              # invalid date dropped
    assert row["date_of_birth"] == date(1997, 12, 13)


def test_ind_account_type_mapping():
    raw = pd.DataFrame({
        "id": ["2"], "name": ["Rahul"], "dob": ["1982-08-13"], "tier_code": ["GLD"],
        "enrollment_date": ["2022-03-05"], "individual_or_corporate": ["C"],
        "flight_date": ["2022-03-10"], "source_file": ["IND.xlsx"], "load_ts": [pd.NaT],
    })
    assert standardize_ind(raw).iloc[0]["account_type"] == "Corporate"