from microbit import *
from time import sleep_us
from machine import time_pulse_us

TIME_OUT = 100000
ECHO = pin1
TRIGGER = pin1

CELL_MM = 250   # real width of one maze cell in mm (measure yours)
MARGIN = 60     # mm of tolerance; raise if it false-triggers, lower if it misses

def distance():
    ECHO.read_digital()
    TRIGGER.write_digital(1)
    sleep_us(10)
    TRIGGER.write_digital(0)
    ECHO.read_digital()
    ts = time_pulse_us(ECHO, 1, TIME_OUT)
    if ts > 0:
        ts = ts * 17 // 100   # microseconds -> mm
    return ts

def obstacle(open_cells):
    """True if something is closer than the known maze says it should be.
    open_cells = open cells straight ahead before the next known wall."""
    expected = open_cells * CELL_MM + CELL_MM // 2   # robot is mid-cell
    limit = expected - MARGIN
    hits = 0
    for _ in range(3):
        d = distance()
        if 0 < d < limit:
            hits += 1
        sleep(30)
    return hits >= 2