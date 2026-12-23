# MSSQL Films Analytics

A relational database and Python data-access layer built on Microsoft SQL Server (`T-SQL`) and `pyodbc`. The project ingests film ratings from CSV, enforces rating bounds, assigns sequential primary keys via an `INSTEAD OF INSERT` trigger, and generates yearly rating summaries using user-defined functions and a stored procedure.

## Architecture & Database Objects

The `sql/` directory contains the database setup scripts ordered by execution dependency:

1. **`01_create_films.sql`** — Creates the `Films` table (`FID`, `TITLE`, `PROD_YEAR`, `RATING`) with a `CHECK` constraint enforcing `0 <= RATING <= 10`.
2. **`02_create_annual_summary.sql`** — Creates the `AnnualSummary` table (`PROD_YEAR`, `FID`, `RATED_ABOVE_8`) linked to `Films(FID)` via foreign key.
3. **`03_trigger_auto_add_fid.sql`** — Defines the `AutoAddFID` `INSTEAD OF INSERT` trigger to assign sequential `FID` values starting from `0` without `IDENTITY` or `SEQUENCE`.
4. **`04_fn_get_best_film.sql`** — Scalar UDF `GetBestFilm(@P_YEAR)` returning the `FID` of the highest-rated film for a given production year.
5. **`05_fn_get_num_above_8.sql`** — Scalar UDF `GetNumAbove8(@P_YEAR)` returning the count of films in a given year with `RATING > 8`.
6. **`06_sp_add_summary_items.sql`** — Stored procedure `AddSummaryItems` populating `AnnualSummary` across distinct production years using both scalar UDFs.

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
