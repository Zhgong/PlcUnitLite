(* Multi-cycle asynchronous E2E scenario runner bound to Tab 2 Visu_PlcUnitPanel. *)
PROGRAM PRG_AsyncE2ETests
VAR
    xRunAll      : BOOL := TRUE;
    xActive      : BOOL := FALSE;
    iScenario    : INT := 0;
    fbValve      : FB_ValveController;
    fbStep       : PlcUnit.FB_AsyncTestStep;
    fbHoldProbe  : PlcUnit.FB_AsyncTestStep;
    fbRunner     : PlcUnit.FB_AsyncTestRunner;
    stSummary    : PlcUnit.ST_UnitTestSummary;
    xOpenCmd     : BOOL := FALSE;
    xCloseCmd    : BOOL := FALSE;
    xResetFault  : BOOL := FALSE;
END_VAR
