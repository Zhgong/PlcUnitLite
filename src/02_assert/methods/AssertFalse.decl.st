(* Asserts that a BOOL condition evaluates to FALSE. Returns TRUE if the assertion passed. *)
METHOD AssertFalse : BOOL
VAR_INPUT
    (* Condition expected to be FALSE. *)
    xCond     : BOOL;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
