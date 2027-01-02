(* Asserts that two UDINT unsigned integer values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertUdintEq : BOOL
VAR_INPUT
    (* Expected UDINT value. *)
    udiExpected : UDINT;
    (* Actual UDINT value under test. *)
    udiActual   : UDINT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName   : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
