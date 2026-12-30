(* Aggregated test run summary shared between runners, FB_TestReportFormatter, Visu_PlcUnitPanel, and host exporters. *)
TYPE ST_UnitTestSummary :
STRUCT
    (* TRUE after FinishRun() completes the current run. *)
    xDone              : BOOL;
    (* TRUE when xDone is TRUE and iFailed = 0 across all suites. *)
    xAllPassed         : BOOL;
    (* Monotonically incremented run counter. *)
    iRunCount          : INT;
    (* Total number of executed assertions across all suites (excluding skips). *)
    iTotal             : INT;
    (* Total number of passed assertions across all suites. *)
    iPassed            : INT;
    (* Total number of failed assertions across all suites. *)
    iFailed            : INT;
    (* Number of populated suite/scenario slots (1..PlcUnitConfig.MAX_SUITES). *)
    iSuiteCount        : INT;
    (* Short human-readable banner text (e.g. 'ALL 12 / 12 PASSED'). *)
    sStatusText        : STRING(40) := 'NOT RUN';
    (* First failure encountered across all suites, or 'NONE'. *)
    sFirstFail         : STRING(100) := 'NONE';
    (* ARGB banner background color for Visu_PlcUnitPanel. *)
    dwBannerColor      : DWORD := 16#FFDBEAFE;
    (* Display name for each suite/scenario slot. *)
    arSuiteName        : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF STRING(32);
    (* Executed assertion count for each suite/scenario slot. *)
    arSuiteTotal       : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    (* Passed assertion count for each suite/scenario slot. *)
    arSuitePassed      : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    (* Failed assertion count for each suite/scenario slot. *)
    arSuiteFailed      : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    (* TRUE when the suite/scenario slot passed with zero failures. *)
    arSuitePass        : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF BOOL;
    (* ARGB accent stripe color for each suite card in Visu_PlcUnitPanel. *)
    arSuiteColor       : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF DWORD;
    (* Total number of skipped test cases across all suites. *)
    iSkipped           : INT := 0;
    (* Total elapsed run duration in milliseconds. *)
    udiDuration_Ms     : UDINT := 0;
    (* Skipped test case count for each suite/scenario slot. *)
    arSuiteSkipped     : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF INT;
    (* Elapsed execution duration in milliseconds for each suite/scenario slot. *)
    arSuiteDuration_Ms : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF UDINT;
END_STRUCT
END_TYPE
