(* Asserts that two INT values are equal. Returns TRUE if the assertion passed. *)
METHOD AssertIntEq : BOOL
VAR_INPUT
    (* Expected INT value. *)
    iExpected : INT;
    (* Actual INT value under test. *)
    iActual   : INT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
