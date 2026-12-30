(* Snapshots current counters, skip count, elapsed duration, and color into an ST_TestSuiteResult struct. *)
METHOD GetResult : ST_TestSuiteResult
VAR_INPUT
    (* Display name assigned to the returned suite result (up to 32 characters). *)
    sName : STRING(32);
END_VAR
