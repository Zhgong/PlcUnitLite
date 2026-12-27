(* Pure clamp helper used to demonstrate synchronous unit testing with PlcUnitLite. *)
FUNCTION FC_Clamp : LREAL
VAR_INPUT
    rVal : LREAL;
    rMin : LREAL;
    rMax : LREAL;
END_VAR
