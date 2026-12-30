(* Zero-third-party-dependency in-PLC test report formatter (TAP v13 and CSV).

Uses only the system ``Standard`` library (no ``SysFile`` dependency) and stores formatted output lines
in ``arLines[1..iLineCount]`` for inspection, OPC UA/MCP readback, or custom transport.
*)
FUNCTION_BLOCK FB_TestReportFormatter
VAR_OUTPUT
    (* Output buffer holding formatted report lines (1..iLineCount). *)
    arLines    : ARRAY[1..PlcUnitConfig.MAX_REPORT_LINES] OF STRING(255);
    (* Number of valid lines written to arLines. *)
    iLineCount : INT;
    (* Active report format identifier: 'NONE', 'TAP', or 'CSV'. *)
    sFormat    : STRING(16) := 'NONE';
END_VAR
