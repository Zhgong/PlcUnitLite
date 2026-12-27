(* Minimal multi-cycle valve state machine for Unit + Async E2E QuickStart demos. *)
FUNCTION_BLOCK FB_ValveController
VAR_INPUT
    xOpenCmd    : BOOL;
    xCloseCmd   : BOOL;
    xResetFault : BOOL;
    udiDt_Ms    : UDINT := 20;
END_VAR
VAR_OUTPUT
    rPosition_Pct : LREAL := 0.0;
    xOpened       : BOOL := FALSE;
    xClosed       : BOOL := TRUE;
    xFault        : BOOL := FALSE;
END_VAR
VAR
    rStep_Pct : LREAL;
END_VAR
