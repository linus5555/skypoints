"""Date parsing for the SkyPoints pipeline.

Each country stores dates differently:
  - AUS: ISO text, e.g. '2022-05-11'
  - IND: ISO text with a time part, e.g. '1998-12-01 00:00:00'
  - USA: integer style MMDDYYYY, e.g. '6152022' (-> 06/15/2022)

parse_date turns any of these into a real date, or None when the value is
missing or cannot be parsed. It never raises on bad data.
"""

import math
from datetime import datetime


def _is_missing(value) -> bool:
    """True for blanks, the literal 'NULL', pandas NaN, etc."""
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return str(value).strip().lower() in ("", "null", "nan", "none")


def parse_date(value, fmt: str):
    """Parse a raw date value into a datetime.date, or None.

    fmt:
        "iso"          -> 'YYYY-MM-DD' (optional trailing time); AUS and IND
        "us_mmddyyyy"  -> integer-style MMDDYYYY; USA
    Returns None for missing or unparseable values.
    Raises ValueError only for an unknown fmt (a programming error).
    """
    if fmt not in ("iso", "us_mmddyyyy"):
        raise ValueError(f"Unknown date format: {fmt}")

    if _is_missing(value):
        return None

    text = str(value).strip()
    try:
        if fmt == "iso":
            date_part = text.split(" ")[0]           # drop any time portion
            return datetime.strptime(date_part, "%Y-%m-%d").date()
        else:  # us_mmddyyyy
            if text.endswith(".0"):                  # Excel may read 6152022 as 6152022.0
                text = text[:-2]
            padded = text.zfill(8)                   # 6152022 -> 06152022
            return datetime.strptime(padded, "%m%d%Y").date()
    except ValueError:
        return None