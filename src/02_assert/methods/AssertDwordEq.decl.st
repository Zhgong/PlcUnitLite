(* Asserts that two DWORD bitmask/status values are equal. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertDwordEq : BOOL
VAR_INPUT
    (* Expected DWORD value. *)
    dwExpected : DWORD;
    (* Actual DWORD value under test. *)
    dwActual   : DWORD;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName  : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
