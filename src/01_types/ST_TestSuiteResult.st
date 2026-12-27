TYPE ST_TestSuiteResult :
STRUCT
    sName      : STRING(32);
    iTotal     : INT;
    iPassed    : INT;
    iFailed    : INT;
    xAllPassed : BOOL;
    sFirstFail : STRING(100) := 'NONE';
    dwColor    : DWORD := 16#FFDBEAFE;
END_STRUCT
END_TYPE
