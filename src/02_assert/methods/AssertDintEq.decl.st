(* Asserts that two DINT values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertDintEq : BOOL
VAR_INPUT
    (* Expected DINT value. *)
    diExpected : DINT;
    (* Actual DINT value under test. *)
    diActual   : DINT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName  : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
