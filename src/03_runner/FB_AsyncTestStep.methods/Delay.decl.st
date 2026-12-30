(* Non-blocking wait for udiDelay_Ms milliseconds. Advances iStep and returns TRUE once the delay elapses. *)
METHOD Delay : BOOL
VAR_INPUT
    (* Desired delay duration in milliseconds. *)
    udiDelay_Ms : UDINT;
    (* Elapsed task cycle delta time in milliseconds added on each call. *)
    udiDt_Ms    : UDINT;
END_VAR
