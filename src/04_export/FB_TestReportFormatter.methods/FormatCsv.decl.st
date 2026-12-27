METHOD FormatCsv : INT
VAR_IN_OUT
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    i       : INT;
    iCount  : INT;
    sLine   : STRING(255);
    sStatus : STRING(8);
END_VAR