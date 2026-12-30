(* Asserts that two DWORD bitmask/status values are equal. Returns TRUE if the assertion passed. *)
METHOD AssertDwordEq : BOOL
VAR_INPUT
    (* Expected DWORD value. *)
    dwExpected : DWORD;
    (* Actual DWORD value under test. *)
    dwActual   : DWORD;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName  : STRING(80);
END_VAR
