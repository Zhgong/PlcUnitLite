METHOD RecordSlot
VAR_INPUT
    iSlot      : INT;
    sName      : STRING(32);
    iTotal     : INT;
    iPassed    : INT;
    iFailed        : INT;
    sFirstFail     : STRING(100);
    udiDuration_Ms : UDINT := 0;
    iSkipped       : INT := 0;
END_VAR
VAR
    udiDur : UDINT;
END_VAR
