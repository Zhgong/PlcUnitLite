TYPE ST_UnitTestSummary :
STRUCT
    xDone         : BOOL;
    xAllPassed    : BOOL;
    iRunCount     : INT;
    iTotal        : INT;
    iPassed       : INT;
    iFailed       : INT;
    iSuiteCount   : INT;
    sStatusText   : STRING(40) := 'NOT RUN';
    sFirstFail    : STRING(100) := 'NONE';
    dwBannerColor : DWORD := 16#FFDBEAFE;
    arSuiteName   : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF STRING(32);
    arSuiteTotal  : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    arSuitePassed : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    arSuiteFailed : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    arSuitePass        : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF BOOL;
    arSuiteColor       : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF DWORD;
    iSkipped           : INT := 0;
    udiDuration_Ms     : UDINT := 0;
    arSuiteSkipped     : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    arSuiteDuration_Ms : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF UDINT;
END_STRUCT
END_TYPE
