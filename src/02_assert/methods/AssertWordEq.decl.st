(* Asserts that two WORD values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertWordEq : BOOL
VAR_INPUT
    (* Expected WORD value. *)
    wExpected : WORD;
    (* Actual WORD value under test. *)
    wActual   : WORD;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
