TYPE ST_TestSuiteResult :
STRUCT
    sName      : STRING(32);
    iTotal     : INT;
    iPassed    : INT;
    iFailed    : INT;
    xAllPassed : BOOL;
    sFirstFail     : STRING(100) := 'NONE';
    dwColor        : DWORD := 16#FFDBEAFE;
    iSkipped       : INT := 0;
    udiDuration_Ms : UDINT := 0;
END_STRUCT
END_TYPE
