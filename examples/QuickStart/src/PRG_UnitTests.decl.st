(* Synchronous unit test runner program bound to Tab 1 Visu_PlcUnitPanel. *)
PROGRAM PRG_UnitTests
VAR
    xRunAll   : BOOL := TRUE;
    fbSuites  : FB_TestSuite_MathAndValve;
    fbRunner  : PlcUnit.FB_TestRunner;
    fbReport  : PlcUnit.FB_TestReportFormatter;
    stSummary : PlcUnit.ST_UnitTestSummary;
    stRes     : PlcUnit.ST_TestSuiteResult;
    iTapLines : INT;
END_VAR