(* Asserts that a BOOL condition evaluates to TRUE. Returns TRUE if the assertion passed. *)
METHOD AssertTrue : BOOL
VAR_INPUT
    (* Condition expected to be TRUE. *)
    xCond     : BOOL;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(100);
END_VAR
