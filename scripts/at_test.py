
import os, termios, time, select
def at(port, cmds):
    fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        attrs = termios.tcgetattr(fd)
        attrs[0] = attrs[1] = attrs[3] = 0
        attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
        attrs[4] = attrs[5] = termios.B115200
        termios.tcsetattr(fd, termios.TCSANOW, attrs)
        termios.tcflush(fd, termios.TCIOFLUSH)
        for cmd in cmds:
            os.write(fd, (cmd + "\r").encode())
            buf = b""
            end = time.time() + 2.0
            while time.time() < end:
                r,_,_ = select.select([fd], [], [], 0.2)
                if r:
                    try: d = os.read(fd, 4096)
                    except BlockingIOError: continue
                    if d: buf += d
                    if b"OK" in buf or b"ERROR" in buf: break
            print(">>", cmd)
            print(buf.decode("utf-8", "replace").strip())
    finally:
        os.close(fd)
at("/dev/wwan0at0", ["AT", "AT+CPIN?", "AT+CIMI", "AT+QSIMSTAT?", "AT+CSQ"])
