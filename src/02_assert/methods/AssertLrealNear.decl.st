(* Asserts that ABS(rActual - rExpected) <= rTol for LREAL values. Returns TRUE if the assertion passed. *)
METHOD AssertLrealNear : BOOL
VAR_INPUT
    (* Expected LREAL reference value. *)
    rExpected : LREAL;
    (* Actual LREAL value under test. *)
    rActual   : LREAL;
    (* Maximum allowed absolute difference (inclusive). *)
    rTol      : LREAL;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
