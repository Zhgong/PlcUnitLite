(* Asserts that two TIME durations differ by at most tTol (unsigned-safe difference). On first failure, records ``<sCaseName> [exp=..., act=...]`` in ``sFirstFail``. Returns TRUE if passed. *)
METHOD AssertTimeNear : BOOL
VAR_INPUT
    (* Expected TIME value. *)
    tExpected : TIME;
    (* Actual TIME value under test. *)
    tActual   : TIME;
    (* Maximum allowed absolute difference (inclusive). *)
    tTol      : TIME;
    (* Diagnostic test case name recorded if the assertion fails. *)
    sCaseName : STRING(80);
END_VAR
VAR
    tDiff : TIME;
    xPass : BOOL;
    sMsg  : STRING(100);
END_VAR
