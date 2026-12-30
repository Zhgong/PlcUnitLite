(* Highlights a scenario slot as RUNNING in stSummary and records its start timestamp for automatic duration tracking. *)
METHOD MarkRunning
VAR_INPUT
    (* 1-indexed scenario slot (1..PlcUnitConfig.MAX_SUITES). *)
    iSlot : INT;
    (* Display name of the scenario (up to 32 characters). *)
    sName : STRING(32);
END_VAR
