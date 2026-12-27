import os, termios, time, select, sys

def at(port, cmds, wait=6.0):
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
            end = time.time() + wait
            while time.time() < end:
                r, _, _ = select.select([fd], [], [], 0.2)
                if r:
                    try:
                        d = os.read(fd, 4096)
                    except BlockingIOError:
                        continue
                    if d:
                        buf += d
                    s = buf.replace(b"\r", b"")
                    if b"\nOK\n" in s or s.endswith(b"OK\n") or b"ERROR" in buf:
                        time.sleep(0.3)
                        try:
                            buf += os.read(fd, 4096)
                        except Exception:
                            pass
                        break
            print(">>", cmd, "=>", repr(buf.decode("utf-8", "replace").strip()))
    finally:
        os.close(fd)

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/wwan0at0"
at(port, [
    "AT", "AT+CFUN?", "AT+CPIN?", "AT+CSQ", "AT+CREG?", "AT+CEREG?", "AT+CGATT?",
    "AT+COPS?", "AT+QNWINFO", "AT+QENG=\"servingcell\"", "AT+QSPN",
    "AT+COPS=?",
], 8.0)
