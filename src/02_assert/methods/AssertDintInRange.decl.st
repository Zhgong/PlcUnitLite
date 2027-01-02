(* Asserts that a DINT value lies within the inclusive interval [diMin, diMax]. On first failure, records ``<sCaseName> [min=..., max=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertDintInRange : BOOL
VAR_INPUT
    (* Actual DINT value under test. *)
    diActual  : DINT;
    (* Inclusive lower bound. *)
    diMin     : DINT;
    (* Inclusive upper bound. *)
    diMax     : DINT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
