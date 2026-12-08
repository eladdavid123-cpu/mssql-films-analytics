CREATE PROCEDURE AddSummaryItems
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO AnnualSummary (PROD_YEAR, FID, RATED_ABOVE_8)
    SELECT DISTINCT
        PROD_YEAR,
        dbo.GetBestFilm(PROD_YEAR) AS FID,
        dbo.GetNumAbove8(PROD_YEAR) AS RATED_ABOVE_8
    FROM Films f
    WHERE PROD_YEAR IS NOT NULL
      AND NOT EXISTS (
          SELECT 1
          FROM AnnualSummary a
          WHERE a.PROD_YEAR = f.PROD_YEAR
      );
END;
