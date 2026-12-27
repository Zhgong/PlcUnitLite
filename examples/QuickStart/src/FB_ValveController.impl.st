IF xOpenCmd AND xCloseCmd THEN
    xFault := TRUE;
ELSIF xResetFault AND NOT xOpenCmd AND NOT xCloseCmd THEN
    xFault := FALSE;
END_IF

IF NOT xFault THEN
    rStep_Pct := UDINT_TO_LREAL(udiDt_Ms) * 0.5;
    IF xOpenCmd THEN
        rPosition_Pct := FC_Clamp(rPosition_Pct + rStep_Pct, 0.0, 100.0);
    ELSIF xCloseCmd THEN
        rPosition_Pct := FC_Clamp(rPosition_Pct - rStep_Pct, 0.0, 100.0);
    END_IF
END_IF

xOpened := (rPosition_Pct >= 99.9);
xClosed := (rPosition_Pct <= 0.1);
