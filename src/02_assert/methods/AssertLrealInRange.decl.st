(* Asserts that an LREAL value lies within the inclusive interval [rMin, rMax]. On first failure, records ``<sCaseName> [min=..., max=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertLrealInRange : BOOL
VAR_INPUT
    (* Actual LREAL value under test. *)
    rActual   : LREAL;
    (* Inclusive lower bound. *)
    rMin      : LREAL;
    (* Inclusive upper bound. *)
    rMax      : LREAL;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
