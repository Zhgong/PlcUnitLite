IF xRunAll AND NOT xActive THEN
    xRunAll := FALSE;
    xActive := TRUE;
    iScenario := 1;
    xOpenCmd := FALSE;
    xCloseCmd := FALSE;
    xResetFault := TRUE;
    fbRunner.BeginRun(2);
    fbRunner.MarkRunning(1, 'E2E-1 Valve Open & Settle');
    fbStep.Begin();
END_IF

IF xActive THEN
    CASE iScenario OF
        1: (* E2E-1: Open valve over multiple cycles, settle, and assert position *)
            xResetFault := FALSE;
            CASE fbStep.iStep OF
                1:
                    xOpenCmd := TRUE;
                    xCloseCmd := FALSE;
                    fbStep.WaitUntil(fbValve.xOpened, 2000, 20, 'Valve opened');
                2:
                    fbStep.AssertHold(fbValve.xOpened AND (NOT fbValve.xFault), 200, 20, 'Valve held open without fault');
                3:
                    fbStep.AssertNow(fbValve.rPosition_Pct >= 99.9, 'Position >= 99.9%');
                    IF fbStep.eState = PlcUnit.E_AsyncTestState.RUNNING THEN
                        fbStep.FinishPass();
                    END_IF
            END_CASE

            IF fbStep.eState <> PlcUnit.E_AsyncTestState.RUNNING THEN
                fbRunner.RecordSlot(1, 'E2E-1 Valve Open & Settle', fbStep.iTotal, fbStep.iPassed, fbStep.iFailed, fbStep.sFirstFail);
                iScenario := 2;
                fbRunner.MarkRunning(2, 'E2E-2 Close & Interlock Fault');
                fbStep.Begin();
            END_IF

        2: (* E2E-2: Close valve, trigger dual-command fault, then clear fault *)
            CASE fbStep.iStep OF
                1:
                    xOpenCmd := FALSE;
                    xCloseCmd := TRUE;
                    xResetFault := FALSE;
                    fbStep.WaitUntil(fbValve.xClosed, 2000, 20, 'Valve closed');
                2:
                    xOpenCmd := TRUE;
                    xCloseCmd := TRUE;
                    xResetFault := FALSE;
                    fbStep.WaitUntil(fbValve.xFault, 500, 20, 'Dual-cmd fault latched');
                3:
                    xOpenCmd := FALSE;
                    xCloseCmd := FALSE;
                    xResetFault := TRUE;
                    fbStep.WaitUntil(NOT fbValve.xFault, 500, 20, 'Fault cleared');
                4:
                    fbHoldProbe.Begin();
                    fbHoldProbe.AssertHold(TRUE, 100, 20, 'Transient drop');
                    fbHoldProbe.AssertHold(FALSE, 100, 20, 'Transient drop');
                    fbStep.AssertNow((fbHoldProbe.eState = PlcUnit.E_AsyncTestState.FAILED) AND (fbHoldProbe.iFailed = 1), 'AssertHold detects mid-window drop');
                    IF fbStep.eState = PlcUnit.E_AsyncTestState.RUNNING THEN
                        fbStep.FinishPass();
                    END_IF
            END_CASE

            IF fbStep.eState <> PlcUnit.E_AsyncTestState.RUNNING THEN
                fbRunner.RecordSlot(2, 'E2E-2 Close & Interlock Fault', fbStep.iTotal, fbStep.iPassed, fbStep.iFailed, fbStep.sFirstFail);
                fbRunner.FinishRun();
                xActive := FALSE;
                xOpenCmd := FALSE;
                xCloseCmd := FALSE;
                xResetFault := FALSE;
                iScenario := 0;
            END_IF
    END_CASE
END_IF

fbValve(
    xOpenCmd := xOpenCmd,
    xCloseCmd := xCloseCmd,
    xResetFault := xResetFault,
    udiDt_Ms := 20
);

stSummary := fbRunner.stSummary;
