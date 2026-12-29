fbAssert.Reset();

fbAssert.AssertLrealNear(FC_Clamp(50.0, 0.0, 100.0), 50.0, 1E-6, 'Clamp inside range');
fbAssert.AssertLrealNear(FC_Clamp(-12.5, 0.0, 100.0), 0.0, 1E-6, 'Clamp low saturation');
fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'Clamp high saturation');
fbAssert.AssertLrealInRange(FC_Clamp(0.0, 0.0, 100.0), 0.0, 100.0, 'Clamp in [0, 100]');
fbAssert.AssertRealNear(REAL#12.34, REAL#12.35, REAL#0.02, 'REAL near check');
fbAssert.AssertDwordEq(DWORD#16#00FF, DWORD#16#00FF, 'DWORD mask eq');
fbAssert.AssertUdintEq(UDINT#1000, UDINT#1000, 'UDINT counter eq');
fbAssert.AssertTimeNear(T#102ms, T#100ms, T#5ms, 'TIME jitter tolerance');
fbAssert.Skip('Optional HW calibration');

RunMathSuite := fbAssert.GetResult('Math & v2.3 Asserts');
