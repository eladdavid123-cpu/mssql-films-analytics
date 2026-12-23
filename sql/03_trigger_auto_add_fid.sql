CREATE TRIGGER AutoAddFID
ON Films
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @MAX_FID BIGINT;

    -- Hold the lock until commit so concurrent inserts cannot reuse an FID.
    SELECT @MAX_FID = ISNULL(MAX(FID), -1)
    FROM Films WITH (TABLOCKX, HOLDLOCK);

    INSERT INTO Films (FID, TITLE, PROD_YEAR, RATING)
    SELECT
        @MAX_FID + ROW_NUMBER() OVER (ORDER BY (SELECT NULL)),
        TITLE,
        PROD_YEAR,
        RATING
    FROM inserted;
END;
