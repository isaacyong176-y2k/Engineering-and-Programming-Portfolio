#Project 2 Robot Code
#
#Team 12
#
#Authors:
#Thomas Odrobina
#Jasmeh Sudan
#Isaac Yong
#Lawrence Foster

from microbit import *
import radio
import maze as mz
import motors as m
import sonar

CHANNEL = 12         # your team number, same as the sender
START_HEADING = 2    # which way the robot faces at S (2 = down the screen)
FAST_DELAY = 40      # search animation delay when re-planning

def get_map():
    radio.config(channel=CHANNEL)
    radio.on()
    display.show("?")
    while True:
        radio.send("request")
        sleep(500)
        msg = radio.receive()
        if msg:
            msg = msg.strip().upper()
            if len(msg) == 25 and "S" in msg and "X" in msg:
                radio.off()    # frees memory for the search
                return msg

def drive_path(grid, path, heading, check):
    """Drive the path. If check is True, look for obstructions before each move."""
    while len(path) > 1:
        cur = path[0]
        nxt = path[1]
        wanted = mz.heading_between(cur, nxt)

        for t in mz.turns_for(heading, wanted):
            if t == "R":
                m.goRight()
            else:
                m.goLeft()
        heading = wanted

        if check:
            n = mz.open_cells_ahead(grid, cur[0], cur[1], heading)
            if sonar.obstacle(n):
                display.show("!")
                sleep(500)

                # Edit the grid, then rerun the same algorithm on it
                mz.block_cell(grid, nxt)
                mz.move_start(grid, cur)
                mz.SEARCH_DELAY = FAST_DELAY
                steps, new_path = mz.find_shortest_path(grid)

                if new_path is None:
                    display.show(Image.SAD)
                    return False
                path = new_path
                mz.show_path(grid, path)
                continue

        m.goStraight()
        path = path[1:]

    display.show(Image.HAPPY)
    return True

# ---------- Setup and task 1 ----------
m.setup()
MAP = get_map()
grid = mz.make_grid(MAP)
mz.show_grid(grid)
sleep(1500)

steps, path = mz.find_shortest_path(grid)

if steps is None:
    display.scroll("No path")
else:
    mz.show_path(grid, path)
    display.show("A")
    while not button_a.was_pressed():
        sleep(50)
    drive_path(grid, path, START_HEADING, False)

    # ---------- Repeat runs on the same maze ----------
    # Put the robot back on S, then press A (plain run) or B (obstacle-aware run)
    while True:
        if button_a.was_pressed():
            fresh = mz.make_grid(MAP)
            drive_path(fresh, path, START_HEADING, False)
        elif button_b.was_pressed():
            fresh = mz.make_grid(MAP)
            mz.show_grid(fresh)
            drive_path(fresh, path, START_HEADING, True)
        sleep(50)