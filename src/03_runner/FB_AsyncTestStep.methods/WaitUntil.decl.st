(* Polls a condition until TRUE or timeout expires. Advances iStep and returns TRUE on success; sets TIMEOUT on expiry. *)
METHOD WaitUntil : BOOL
VAR_INPUT
    (* Condition to wait for across PLC cycles. *)
    xCond         : BOOL;
    (* Maximum wait time in milliseconds before failing with TIMEOUT. *)
    udiTimeout_Ms : UDINT;
    (* Elapsed task cycle delta time in milliseconds added on each call. *)
    udiDt_Ms      : UDINT;
    (* Diagnostic label recorded when the wait times out. *)
    sCaseName     : STRING(80);
END_VAR
