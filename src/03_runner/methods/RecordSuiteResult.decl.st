(* Appends a suite result produced by FB_TestAssert.GetResult() into stSummary. *)
METHOD RecordSuiteResult
VAR_INPUT
    (* Completed suite result struct including counts, skips, and duration. *)
    stResult : ST_TestSuiteResult;
END_VAR
