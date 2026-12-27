IF xRunAll THEN
    xRunAll := FALSE;
    fbRunner.BeginRun();

    stRes := fbSuites.RunMathSuite();
    fbRunner.RecordSuite('Math Clamp [FC_Clamp]', stRes.iTotal, stRes.iPassed, stRes.iFailed, stRes.sFirstFail);

    stRes := fbSuites.RunValveSuite();
    fbRunner.RecordSuite('Valve Logic [FB_Valve]', stRes.iTotal, stRes.iPassed, stRes.iFailed, stRes.sFirstFail);

    fbRunner.FinishRun();
    stSummary := fbRunner.stSummary;
    iTapLines := fbReport.FormatTap(stSummary);
END_IF