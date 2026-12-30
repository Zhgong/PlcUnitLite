(* Records the final result of a scenario slot and computes elapsed duration automatically if udiDuration_Ms = 0. *)
METHOD RecordSlot
VAR_INPUT
    (* 1-indexed scenario slot (1..PlcUnitConfig.MAX_SUITES). *)
    iSlot          : INT;
    (* Display name of the scenario (up to 32 characters). *)
    sName          : STRING(32);
    (* Total executed assertions/waits in the scenario. *)
    iTotal         : INT;
    (* Passed assertion/wait count in the scenario. *)
    iPassed        : INT;
    (* Failed assertion/wait count in the scenario. *)
    iFailed        : INT;
    (* First failure label in the scenario, or 'NONE'. *)
    sFirstFail     : STRING(100);
    (* Explicit duration in ms; if 0, measured automatically since MarkRunning(). *)
    udiDuration_Ms : UDINT := 0;
    (* Optional skipped test case count in the scenario. *)
    iSkipped       : INT := 0;
END_VAR
VAR
    udiDur : UDINT;
END_VAR
