(* Initializes planned scenario slots (1..iPlannedSuites), resets totals, increments iRunCount, and starts the run timer. *)
METHOD BeginRun
VAR_INPUT
    (* Number of E2E scenario slots planned for this run (clamped to MAX_SUITES). *)
    iPlannedSuites : INT;
END_VAR
VAR
    i : INT;
END_VAR
