fbAssert.Reset();

(* Fresh valve starts closed and healthy *)
fbValve(xOpenCmd := FALSE, xCloseCmd := FALSE, xResetFault := TRUE, udiDt_Ms := 20);
fbAssert.AssertTrue(fbValve.xClosed, 'Valve starts closed');
fbAssert.AssertFalse(fbValve.xFault, 'Valve starts without fault');

(* Conflicting open+close commands must latch xFault *)
fbValve(xOpenCmd := TRUE, xCloseCmd := TRUE, xResetFault := FALSE, udiDt_Ms := 20);
fbAssert.AssertTrue(fbValve.xFault, 'Dual cmd latches fault');

(* Clearing commands and pulsing reset clears xFault *)
fbValve(xOpenCmd := FALSE, xCloseCmd := FALSE, xResetFault := TRUE, udiDt_Ms := 20);
fbAssert.AssertFalse(fbValve.xFault, 'Reset clears fault');

RunValveSuite := fbAssert.GetResult('Valve Logic [FB_Valve]');
