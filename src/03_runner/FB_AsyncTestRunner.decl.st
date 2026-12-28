(* Multi-cycle asynchronous E2E scenario runner writing directly into ST_UnitTestSummary. *)
FUNCTION_BLOCK FB_AsyncTestRunner
VAR_OUTPUT
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    tRunStart   : TIME;
    arSlotStart : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF TIME;
END_VAR
