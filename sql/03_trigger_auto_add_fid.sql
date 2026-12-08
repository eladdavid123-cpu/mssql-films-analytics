CREATE TRIGGER AutoAddFID
ON Films
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH NumberedInserted AS (
        SELECT
            TITLE,
            PROD_YEAR,
            RATING,
            ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS rn
        FROM inserted
    ),
    BaseMax AS (
        SELECT ISNULL(MAX(FID), -1) AS max_fid
        FROM Films
        WHERE FID IS NOT NULL
    )
    UPDATE f
    SET f.FID = b.max_fid + n.rn
    FROM Films f
    CROSS JOIN BaseMax b
    JOIN NumberedInserted n
        ON f.FID IS NULL
       AND f.TITLE = n.TITLE
       AND f.PROD_YEAR = n.PROD_YEAR
       AND f.RATING = n.RATING;
END;
