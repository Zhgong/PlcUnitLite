(* Records a skipped test case without incrementing iTotal or failing the suite. *)
METHOD Skip
VAR_INPUT
    (* Optional label describing the skipped test case. *)
    sCaseName : STRING(80);
END_VAR
