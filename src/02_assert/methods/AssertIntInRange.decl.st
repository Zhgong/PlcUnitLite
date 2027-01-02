(* Asserts that an INT value lies within the inclusive interval [iMin, iMax]. On first failure, records ``<sCaseName> [min=..., max=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertIntInRange : BOOL
VAR_INPUT
    (* Actual INT value under test. *)
    iActual   : INT;
    (* Inclusive lower bound. *)
    iMin      : INT;
    (* Inclusive upper bound. *)
    iMax      : INT;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
