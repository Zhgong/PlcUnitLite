(* Asserts that an LREAL value lies within the inclusive interval [rMin, rMax]. Returns TRUE if the assertion passed. *)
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
