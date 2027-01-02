(* Verifies that xCond remains continuously TRUE across udiDuration_Ms. Fails immediately on any FALSE scan; advances iStep after the hold window completes. *)
METHOD AssertHold : BOOL
VAR_INPUT
    (* Condition that must stay continuously TRUE for the entire hold window. *)
    xCond          : BOOL;
    (* Required continuous hold duration in milliseconds. *)
    udiDuration_Ms : UDINT;
    (* Elapsed task cycle delta time in milliseconds added on each call. *)
    udiCycle_Ms    : UDINT;
    (* Diagnostic label recorded when the hold condition drops. *)
    sLabel         : STRING(80);
END_VAR
