import sys
import time

import serial

with serial.Serial("/dev/ttyACM0", 115200, timeout=0.5, write_timeout=3) as s:
    s.write(("\r" + sys.argv[1] + "\r").encode())
    time.sleep(0.3)
    while d := s.read(4096):
        print(d.decode(errors="replace"), end="")
