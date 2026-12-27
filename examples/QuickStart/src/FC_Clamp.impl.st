IF rVal < rMin THEN
    FC_Clamp := rMin;
ELSIF rVal > rMax THEN
    FC_Clamp := rMax;
ELSE
    FC_Clamp := rVal;
END_IF
