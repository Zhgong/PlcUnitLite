(* Asserts that two INT values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertIntEq : BOOL
VAR_INPUT
    (* Expected INT value. *)
    iExpected : INT;
    (* Actual INT value under test. *)
    iActual   : INT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
