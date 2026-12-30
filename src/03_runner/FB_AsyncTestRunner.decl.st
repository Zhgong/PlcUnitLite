(* Multi-cycle asynchronous E2E scenario runner writing directly into ST_UnitTestSummary.

Automatically measures per-scenario duration between ``MarkRunning()`` and ``RecordSlot()`` and shares
the exact same ``ST_UnitTestSummary`` format and ``Visu_PlcUnitPanel`` dashboard as ``FB_TestRunner``.
*)
FUNCTION_BLOCK FB_AsyncTestRunner
VAR_OUTPUT
    (* Aggregated E2E scenario summary updated by BeginRun(), MarkRunning(), RecordSlot(), and FinishRun(). *)
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    tRunStart   : TIME;
    arSlotStart : ARRAY[1..PlcUnitConfig.MAX_SUITES] OF TIME;
END_VAR
