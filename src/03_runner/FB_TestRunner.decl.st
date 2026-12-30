(* Generic zero-third-party-dependency synchronous unit test suite aggregator and summary formatter.

Aggregates up to ``PlcUnitConfig.MAX_SUITES`` suite results into ``stSummary`` for direct binding to
``Visu_PlcUnitPanel``, ``FB_TestReportFormatter``, and the host ``export_report.py`` CLI.
*)
FUNCTION_BLOCK FB_TestRunner
VAR_OUTPUT
    (* Aggregated test run summary updated by BeginRun(), RecordSuite*(), and FinishRun(). *)
    stSummary : ST_UnitTestSummary;
END_VAR
VAR
    tRunStart : TIME;
END_VAR
