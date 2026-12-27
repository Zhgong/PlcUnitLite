(* Zero-third-party-dependency in-PLC test report formatter (TAP v13 / CSV). *)
FUNCTION_BLOCK FB_TestReportFormatter
VAR_OUTPUT
    arLines    : ARRAY[1..PlcUnitConfig.MAX_REPORT_LINES] OF STRING(255);
    iLineCount : INT;
    sFormat    : STRING(16) := 'NONE';
END_VAR