(* Asserts exact equality between two STRING(100) values. Returns TRUE if the assertion passed. *)
METHOD AssertStringEq : BOOL
VAR_INPUT
    (* Expected string value. *)
    sExpected : STRING(100);
    (* Actual string value under test. *)
    sActual   : STRING(100);
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
