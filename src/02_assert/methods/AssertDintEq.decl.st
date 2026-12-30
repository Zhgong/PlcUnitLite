(* Asserts that two DINT values are equal. Returns TRUE if the assertion passed. *)
METHOD AssertDintEq : BOOL
VAR_INPUT
    (* Expected DINT value. *)
    diExpected : DINT;
    (* Actual DINT value under test. *)
    diActual   : DINT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName  : STRING(80);
END_VAR
