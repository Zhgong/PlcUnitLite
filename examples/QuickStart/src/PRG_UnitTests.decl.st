(* Synchronous unit test runner program bound to Tab 1 Visu_PlcUnitPanel. *)
PROGRAM PRG_UnitTests
VAR
    xRunAll   : BOOL := TRUE;
    fbSuites  : FB_TestSuite_MathAndValve;
    fbRunner  : PlcUnit.FB_TestRunner;
    stSummary : PlcUnit.ST_UnitTestSummary;
    stRes     : PlcUnit.ST_TestSuiteResult;
END_VAR
