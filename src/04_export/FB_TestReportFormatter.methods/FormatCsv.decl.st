(* Formats stSummary as CSV (including skipped and duration_ms columns) into arLines. Returns number of lines written. *)
METHOD FormatCsv : INT
VAR_IN_OUT
    (* Aggregated test summary to serialize. *)
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    i       : INT;
    iCount  : INT;
    sLine   : STRING(255);
    sStatus : STRING(8);
END_VAR
