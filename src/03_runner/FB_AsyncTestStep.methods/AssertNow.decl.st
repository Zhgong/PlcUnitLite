(* Evaluates a condition immediately. Increments pass/fail counters, sets FAILED on error, and returns the condition result. *)
METHOD AssertNow : BOOL
VAR_INPUT
    (* Condition expected to be TRUE. *)
    xCond     : BOOL;
    (* Diagnostic label recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
