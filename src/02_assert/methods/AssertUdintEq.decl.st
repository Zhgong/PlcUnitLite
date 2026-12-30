(* Asserts that two UDINT unsigned integer values are equal. Returns TRUE if the assertion passed. *)
METHOD AssertUdintEq : BOOL
VAR_INPUT
    (* Expected UDINT value. *)
    udiExpected : UDINT;
    (* Actual UDINT value under test. *)
    udiActual   : UDINT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName   : STRING(80);
END_VAR
