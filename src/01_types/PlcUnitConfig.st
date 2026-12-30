(* Global compile-time configuration constants for PlcUnitLite. *)
{attribute 'qualified_only'}
VAR_GLOBAL CONSTANT
    (* Maximum number of test suites or async E2E scenarios stored in one ST_UnitTestSummary. *)
    MAX_SUITES       : INT := 16;
    (* Maximum number of formatted output lines buffered by FB_TestReportFormatter. *)
    MAX_REPORT_LINES : INT := 32;
END_VAR
