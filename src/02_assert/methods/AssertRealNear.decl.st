(* Asserts that ABS(rActual - rExpected) <= rTol for REAL values. On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertRealNear : BOOL
VAR_INPUT
    (* Expected REAL reference value. *)
    rExpected : REAL;
    (* Actual REAL value under test. *)
    rActual   : REAL;
    (* Maximum allowed absolute difference (inclusive). *)
    rTol      : REAL;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
