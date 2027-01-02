fbAssert.Reset();

fbAssert.AssertLrealNear(FC_Clamp(50.0, 0.0, 100.0), 50.0, 1E-6, 'Clamp inside range');
fbAssert.AssertLrealNear(FC_Clamp(-12.5, 0.0, 100.0), 0.0, 1E-6, 'Clamp low saturation');
fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'Clamp high saturation');
fbAssert.AssertLrealInRange(FC_Clamp(0.0, 0.0, 100.0), 0.0, 100.0, 'Clamp in [0, 100]');
fbAssert.AssertRealNear(REAL#12.34, REAL#12.35, REAL#0.02, 'REAL near check');
fbAssert.AssertDwordEq(DWORD#16#00FF, DWORD#16#00FF, 'DWORD mask eq');
fbAssert.AssertUdintEq(UDINT#1000, UDINT#1000, 'UDINT counter eq');
fbAssert.AssertTimeNear(T#102ms, T#100ms, T#5ms, 'TIME jitter tolerance');
fbAssert.AssertByteEq(BYTE#16#5A, BYTE#16#5A, 'BYTE eq check');
fbAssert.AssertWordEq(WORD#16#1234, WORD#16#1234, 'WORD eq check');
fbAssert.AssertIntInRange(25, 0, 100, 'INT in [0, 100]');
fbAssert.AssertDintInRange(DINT#50000, DINT#0, DINT#100000, 'DINT in [0, 100000]');
fbAssert.AssertStringContains('PlcUnitLite v2.4 ready', 'v2.4', 'STRING contains check');

(* #13 diagnostic self-test: verify sFirstFail records [exp=..., act=...] *)
fbProbe.Reset();
fbProbe.AssertIntEq(42, 7, 'Probe mismatch');
fbAssert.AssertStringContains(fbProbe.sFirstFail, '[exp=42, act=7]', 'sFirstFail exp/act format');

fbAssert.Skip('Optional HW calibration');

RunMathSuite := fbAssert.GetResult('Math & v2.4 Asserts');
