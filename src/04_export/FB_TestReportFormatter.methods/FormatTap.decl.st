(* Formats stSummary as TAP version 13 (including skipped and duration_ms comments) into arLines. Returns number of lines written. *)
METHOD FormatTap : INT
VAR_IN_OUT
    (* Aggregated test summary to serialize. *)
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    i      : INT;
    iCount : INT;
    sLine  : STRING(255);
END_VAR
