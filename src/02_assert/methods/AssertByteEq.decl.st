(* Asserts that two BYTE values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertByteEq : BOOL
VAR_INPUT
    (* Expected BYTE value. *)
    bExpected : BYTE;
    (* Actual BYTE value under test. *)
    bActual   : BYTE;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
