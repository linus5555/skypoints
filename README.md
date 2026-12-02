# skypoints

# SkyPoints Data Pipeline

A data pipeline that unifies airline loyalty program membership data from three
countries (Australia, India, USA) into a single, clean, queryable warehouse.

## Problem

Each country stores its member data in a different format, with different column
names, different date formats, and different data quality issues. This makes it
impossible to answer simple cross-country questions such as "how many Platinum
members do we have worldwide?" or "which members have gone inactive?"

This pipeline ingests the three sources, standardizes and cleans them, derives
useful attributes (member age, inactivity flag), resolves members who have moved
between countries, and produces per-country member tables plus a flattened view
of reward redemptions.

## Tech Stack

- **Python:** pipeline and transformation logic
- **DuckDB:** local analytical database, used as a Snowflake-compatible stand-in
- **DBeaver:** visual SQL client for inspecting the database
- **pytest:** automated tests
- **Jupyter:** exploration and step-by-step documentation

## Architecture

The pipeline follows a three-layer design:

1. **Raw / landing:** source files loaded as-is, nothing cleaned
2. **Staging:** standardized, cleaned, and unified, with derived columns added
3. **Target:** final per-country member tables

_(Detailed diagram and explanation to be added as the build progresses.)_

## Project Structure

    skypoints/
    ├── data/raw/         # original source files
    ├── sql/              # DDL and transformation SQL (01_raw, 02_staging, 03_target)
    ├── src/skypoints/    # Python pipeline code
    ├── tests/            # pytest tests
    ├── notebooks/        # exploration and explanation notebooks
    ├── requirements.txt
    └── README.md

## Setup

    # 1. Clone the repo
    git clone https://github.com/linus5555/skypoints.git
    cd skypoints

    # 2. Create and activate a virtual environment
    python -m venv .venv
    .venv\Scripts\activate        # Windows

    # 3. Install dependencies
    pip install -r requirements.txt

## How to Run

Build the entire warehouse from the source files with one command:

    python run_pipeline.py

This runs every stage in order (raw, staging, derived columns, target, redemptions,
validations) and prints a data-quality report. The result is a DuckDB database file,
`skypoints.duckdb`, which you can open in DBeaver.

To explore each stage interactively, the notebooks in `notebooks/` walk through the
pipeline step by step.

## Running Tests

    pytest

## Key Design Decisions

- **DuckDB as a Snowflake stand-in:** DuckDB is a local analytical (columnar)
  database with SQL very close to Snowflake. It lets the solution run anywhere
  with no cloud account, while keeping the DDL Snowflake-friendly.
- _(More to document as we go: how "latest record wins" is defined, how members
  are matched across countries, how bad data is handled.)
- Raw layer uses one table per source, with every data column typed as VARCHAR, so ingestion never fails on dirty values. Cleaning and typing are deferred to staging.
- The database is organized into raw, staging, and target schemas, mirroring the three-layer design and keeping the structure Snowflake-friendly.
- Audit columns (source_country, source_file, load_ts) are added to every raw table for traceability._
- Staging is a single unified table across all countries, with a source_country column preserving origin.
- Dates are parsed into real DATE types in staging; missing or invalid dates become NULL rather than failing the load.
- India's account_type (Individual/Corporate) is preserved as a nullable column, empty for the other countries.
- Age and Stale_Member are computed as of a reference date (a parameter, defaulting to today), so runs are deterministic and support point-in-time snapshots.
- Age is NULL when DOB is missing; Stale_Member is NULL when flight date is missing.
- Stale means strictly more than 90 days since the flight date.
- Members are matched across countries on normalized name (UPPER(TRIM(name))), since per-file IDs are not globally unique. Assumption documented: name identifies a member across countries; production would use proper identity resolution.
- "Latest record wins" ranks each member's records by flight_date (newest first), with enrollment_date then source_country as tie-breakers, and missing flight dates ranked last.
- Each member appears in exactly one country target table, decided by their winning record's source country.
- No redemption JSON was provided, so a representative semi-structured sample was created (a nested member object and an items array) and documented as an assumption.
- The feed is flattened to one row per redeemed item, keyed by member_country and member_id for joining back to members.
- A validation suite checks mandatory fields, key-column uniqueness, valid tier codes, date sanity, and unparseable dates (by comparing raw to staging). Each check returns offending rows and is reported by severity.
## Null Handling
- Age is NULL when date of birth is missing (all USA members, and AUS Mike). We never guess an age.
- Stale_Member is NULL when flight date is missing (none in this data, but we handle it anyway).
- 

## Data Quality Issues Handled

- Three date formats: ISO text (AUS), datetime (IND), integer MMDDYYYY (USA), all parsed to real dates.
- Invalid dates (e.g. 2021-13-13) are captured as NULL instead of crashing the load, and flagged by a validation.
- Missing values: USA members and AUS Mike have no date of birth, so age is left NULL rather than guessed.
- Inconsistent schemas: different column names, column sets, and file formats, unified in staging.
- Per-country IDs that are not globally unique, handled by matching on normalized name.
- Duplicate members across countries (moved members), resolved by latest-record-wins.

## Assumptions

- Members are matched across countries on normalized name, since per-file IDs are not globally unique. Production would use stronger identity resolution.
- "Latest" is defined by flight date, with enrollment date and source country as tie-breakers.
- The reference date for age and staleness defaults to today and is a parameter.
- No redemption JSON was provided, so a representative semi-structured sample was created.
- Tier codes PLT, GLD, SLV map to Platinum, Gold, Silver.

## Redemptions

The semi-structured JSON feed is flattened to one row per redeemed item
(`staging.redemptions`), with the nested member object and items array pulled flat.

Joining back to members: each redemption references `member_country` and `member_id`,
which map to `source_country` and `source_member_id` in `staging.members`:

    redemptions.(member_country, member_id) = members.(source_country, source_member_id)

The `staging.member_redemptions` view performs this join. A LEFT JOIN keeps unmatched
redemptions visible as orphans for data-quality review. To attribute redemptions to a
member's current country after a move, join one step further through the resolved
identity (`staging.resolved_members`, matched on normalized name).

## Architecture

The pipeline follows a layered (medallion) design: raw, then staging, then target.

```mermaid
flowchart TD
    AUS[AUS.csv]
    USA[USA.xlsx]
    IND[IND.xlsx]
    JSON[redemptions.json]

    AUS --> RAW
    USA --> RAW
    IND --> RAW

    RAW[Raw layer: per-source tables, all text, unmodified]
    RAW --> STG[Staging: unified and typed, dates parsed, age and stale added]

    STG --> TGT[Target: per-country tables, latest-record-wins]
    STG --> VAL[Validations: mandatory, unique, data issues]

    JSON --> RED[Redemptions: flattened to one row per item]
    RED -->|join on country + member_id| STG
```

- **Raw** keeps each source file exactly as it arrived, so dirty data never breaks the load.
- **Staging** unifies all three countries, parses the dates, and adds the derived columns.
- **Target** splits members into per-country tables, resolving moved members by latest flight.
- **Redemptions** are flattened from JSON and join back to members on country and id.
- **Validations** run against staging to catch data issues.