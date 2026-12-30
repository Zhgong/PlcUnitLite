(* Appends a suite result from raw counts and updates aggregated totals, banner state, and first-failure tracking. *)
METHOD RecordSuite
VAR_INPUT
    (* Display name of the suite (up to 32 characters). *)
    sName          : STRING(32);
    (* Total executed assertions in the suite (excluding skips). *)
    iTotal         : INT;
    (* Passed assertion count in the suite. *)
    iPassed        : INT;
    (* Failed assertion count in the suite. *)
    iFailed        : INT;
    (* First failure label in the suite, or 'NONE'. *)
    sFirstFail     : STRING(100);
    (* Optional elapsed suite duration in milliseconds. *)
    udiDuration_Ms : UDINT := 0;
    (* Optional skipped test case count in the suite. *)
    iSkipped       : INT := 0;
END_VAR
VAR
    iIdx : INT;
END_VAR
