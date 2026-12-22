from microbit import *
import robotbit_library as r

M1A = 0x1
M1B = 0x2
M2A = 0x3
M2B = 0x4

leftMotorSpeed = 64
rightMotorSpeed = 50

def setup():
    r.setup()

def fixLeft():
    r.motor(M2A, 30)
    r.motor(M1A, 0)
    sleep(50)
    r.motor(M2A, 0)
    r.motor(M1A, 0)
    sleep(500)

def goStraight():
    r.motor(M2A, leftMotorSpeed)
    r.motor(M1A, rightMotorSpeed)
    sleep(900)
    r.motor(M2A, 0)
    r.motor(M1A, 0)
    fixLeft()
    sleep(500)

def goLeft():
    r.motor(M2A, -65)
    r.motor(M1A, 50)
    sleep(370)
    r.motor(M2A, 0)
    r.motor(M1A, 0)
    sleep(500)

def goRight():
    r.motor(M2A, 65)
    r.motor(M1A, -50)
    sleep(350)
    r.motor(M2A, 0)
    r.motor(M1A, 0)
    sleep(50)