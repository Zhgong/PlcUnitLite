IF xRunAll THEN
    xRunAll := FALSE;
    fbRunner.BeginRun();

    stRes := fbSuites.RunMathSuite();
    fbRunner.RecordSuiteResult(stRes);

    stRes := fbSuites.RunValveSuite();
    fbRunner.RecordSuiteResult(stRes);

    fbRunner.FinishRun();
    stSummary := fbRunner.stSummary;
    iTapLines := fbReport.FormatTap(stSummary);
END_IF
