import csv
from typing import Optional
import pyodbc


class DatabaseManager:
    """Manages SQL Server connections, CSV ingestion, and summary queries."""

    def __init__(
        self,
        driver: str,
        server: str,
        username: str,
        password: str,
        database: str,
    ) -> None:
        self.driver = driver
        self.server = server
        self.username = username
        self.password = password
        self.database = database

        connection_string = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"UID={self.username};"
            f"PWD={self.password};"
            "TrustServerCertificate=YES;"
        )

        self.conn = pyodbc.connect(connection_string)
        self.cursor = self.conn.cursor()

    def file_to_database(self, path: str, has_header: bool = False) -> None:
        """Load film records from a CSV file (title, prod_year, rating) into Films."""
        with open(path, mode="r", encoding="utf-8", newline="") as csv_file:
            reader = csv.reader(csv_file)
            if has_header:
                next(reader, None)

            rows = [
                (row[0].strip(), int(row[1]), float(row[2]))
                for row in reader
                if row
            ]

        if rows:
            self.cursor.executemany(
                "INSERT INTO Films (TITLE, PROD_YEAR, RATING) VALUES (?, ?, ?)",
                rows,
            )
            self.conn.commit()

    def add_summary_items(self) -> None:
        """Execute the AddSummaryItems stored procedure and commit."""
        self.cursor.execute("EXEC dbo.AddSummaryItems")
        self.conn.commit()

    def get_best_films(self) -> dict[int, str]:
        """Return a mapping of production year to top-rated film title."""
        query = """
            SELECT a.PROD_YEAR, f.TITLE
            FROM AnnualSummary AS a
            INNER JOIN Films AS f
                ON a.FID = f.FID
        """
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        return {int(row.PROD_YEAR): row.TITLE for row in rows}

    def get_n_best_years(self, n: int) -> list[int]:
        """Return top n years by count of films rated > 8, breaking ties by earlier year."""
        if n <= 0:
            return []

        query = """
            SELECT TOP (?) PROD_YEAR
            FROM AnnualSummary
            ORDER BY RATED_ABOVE_8 DESC, PROD_YEAR ASC
        """
        self.cursor.execute(query, int(n))
        rows = self.cursor.fetchall()
        return [int(row.PROD_YEAR) for row in rows]

    def close(self) -> None:
        """Close cursor and database connection."""
        self.cursor.close()
        self.conn.close()

    def __enter__(self) -> "DatabaseManager":
        return self

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: object,
    ) -> None:
        if exc_type is not None:
            self.conn.rollback()
        self.close()
