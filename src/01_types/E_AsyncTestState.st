{attribute 'qualified_only'}
TYPE E_AsyncTestState :
(
    IDLE    := 0,
    RUNNING := 1,
    PASSED  := 2,
    FAILED  := 3,
    TIMEOUT := 4
) := IDLE;
END_TYPE
