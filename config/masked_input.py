from dotenv import load_dotenv
import os
import sys

def masked_input(prompt='Input: '):
    if os.name == 'nt':  # Windows
        import msvcrt # type: ignore
        print(prompt, end='', flush=True)
        pw = ''
        while True:
            ch = msvcrt.getch()
            if ch in {b'\r', b'\n'}:
                print()
                break
            elif ch == b'\x08':  # Backspace
                if len(pw) > 0:
                    pw = pw[:-1]
                    print('\b \b', end='', flush=True)
            elif ch == b'\x03':
                raise KeyboardInterrupt
            else:
                pw += ch.decode('utf-8', errors='ignore')
                print('*', end='', flush=True)
        return pw
    else:  # macOS / Linux
        import termios
        import tty
        print(prompt, end='', flush=True)
        pw = ''
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while True:
                ch = sys.stdin.read(1)
                if ch in ('\r', '\n'):
                    print()
                    break
                elif ch == '\x7f':  # Backspace
                    if len(pw) > 0:
                        pw = pw[:-1]
                        sys.stdout.write('\b \b')
                        sys.stdout.flush()
                elif ch == '\x03':
                    raise KeyboardInterrupt
                else:
                    pw += ch
                    sys.stdout.write('*')
                    sys.stdout.flush()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return pw