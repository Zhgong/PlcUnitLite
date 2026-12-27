fbAssert.Reset();

fbAssert.AssertLrealNear(FC_Clamp(50.0, 0.0, 100.0), 50.0, 1E-6, 'Clamp inside range');
fbAssert.AssertLrealNear(FC_Clamp(-12.5, 0.0, 100.0), 0.0, 1E-6, 'Clamp low saturation');
fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'Clamp high saturation');
fbAssert.AssertLrealNear(FC_Clamp(0.0, 0.0, 100.0), 0.0, 1E-6, 'Clamp exact lower bound');

RunMathSuite := fbAssert.GetResult('Math Clamp [FC_Clamp]');
