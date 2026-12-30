# MSSQL Films Analytics

A relational database and Python data-access layer built on Microsoft SQL Server (`T-SQL`) and `pyodbc`. The project ingests film ratings from CSV, enforces rating bounds, assigns sequential primary keys via an `INSTEAD OF INSERT` trigger, and generates yearly rating summaries using user-defined functions and a stored procedure.

## Schema

```mermaid
erDiagram
    Films ||--o| AnnualSummary : "best film of the year"
    Films {
        bigint FID PK "assigned by a trigger"
        varchar TITLE
        bigint PROD_YEAR
        real RATING "0 to 10"
    }
    AnnualSummary {
        bigint PROD_YEAR PK
        bigint FID FK
        bigint RATED_ABOVE_8
    }
```

## How It Works

```mermaid
flowchart LR
    A[CSV file] --> B[file_to_database]
    B --> C[AutoAddFID trigger]
    C --> D[(Films)]
    D --> E[AddSummaryItems]
    E --> F[(AnnualSummary)]
    F --> G[get_best_films<br/>get_n_best_years]
```

## Architecture & Database Objects

The `sql/` directory contains the database setup scripts ordered by execution dependency:

1. **`01_create_films.sql`** — Creates the `Films` table (`FID`, `TITLE`, `PROD_YEAR`, `RATING`) with a `CHECK` constraint enforcing `0 <= RATING <= 10`.
2. **`02_create_annual_summary.sql`** — Creates the `AnnualSummary` table (`PROD_YEAR`, `FID`, `RATED_ABOVE_8`) linked to `Films(FID)` via foreign key.
3. **`03_trigger_auto_add_fid.sql`** — Defines the `AutoAddFID` `INSTEAD OF INSERT` trigger to assign sequential `FID` values starting from `0` without `IDENTITY` or `SEQUENCE`.
4. **`04_fn_get_best_film.sql`** — Scalar UDF `GetBestFilm(@P_YEAR)` returning the `FID` of the highest-rated film for a given production year (the lower `FID` wins a tie).
5. **`05_fn_get_num_above_8.sql`** — Scalar UDF `GetNumAbove8(@P_YEAR)` returning the count of films in a given year with `RATING > 8`.
6. **`06_sp_add_summary_items.sql`** — Stored procedure `AddSummaryItems` refreshing the existing rows of `AnnualSummary` and adding new production years, using both scalar UDFs.

## Python Client (`DatabaseManager`)

Located in `src/database_manager.py`, `DatabaseManager` wraps `pyodbc` connection management and exposes:

- `file_to_database(path, has_header=False)` — Batch-inserts film records (`title, prod_year, rating`) from CSV into `Films`.
- `add_summary_items()` — Executes `dbo.AddSummaryItems` and commits the summary rows.
- `get_best_films()` — Joins `AnnualSummary` and `Films` to return `{prod_year: title}`.
- `get_n_best_years(n)` — Queries the top `n` years ordered by `RATED_ABOVE_8 DESC`, breaking ties by earlier `PROD_YEAR ASC`.

## Setup & Usage

### Prerequisites
- Python 3.10+
- Microsoft SQL Server instance
- Microsoft ODBC Driver 18 for SQL Server

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Example

Create the tables, trigger, functions and procedure by running the files in `sql/` in order. The CSV file has three columns: title, year and rating.

```python
from src.database_manager import DatabaseManager

with DatabaseManager("ODBC Driver 18 for SQL Server", "localhost",
                     "your_username", "your_password", "films_db") as db:
    db.file_to_database("films.csv")
    db.add_summary_items()
    db.get_best_films()       # {1990: 'Goodfellas', 1991: 'Terminator 2 Judgment Day', ...}
    db.get_n_best_years(3)    # [1995, 1998, 1999]
```

Top rows of the summary, from a file of 170 films:

| Year | Best film | Rating | Films rated above 8 |
|---|---|---|---|
| 1995 | Se7en | 8.6 | 7 |
| 1998 | Saving Private Ryan | 8.6 | 5 |
| 1999 | Fight Club | 8.8 | 5 |
