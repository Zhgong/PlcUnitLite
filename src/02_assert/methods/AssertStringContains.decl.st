(* Asserts that sActual contains sSubstring using ``Standard.FIND``. On first failure, records ``<sCaseName> [sub=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertStringContains : BOOL
VAR_INPUT
    (* Actual string value under test. *)
    sActual    : STRING(100);
    (* Substring expected to appear within sActual. *)
    sSubstring : STRING(80);
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName  : STRING(80);
END_VAR
VAR
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
