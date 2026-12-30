(* Immediately aborts the scenario with eState := FAILED and records sReason if no earlier failure exists. *)
METHOD Abort
VAR_INPUT
    (* Human-readable abort reason recorded in sFirstFail. *)
    sReason : STRING(80);
END_VAR
