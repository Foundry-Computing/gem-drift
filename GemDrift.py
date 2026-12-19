#!/usr/bin/env python3
"""Gem Drift. Run python3 GemDrift.py on Linux or Play.cmd on Windows."""
import os
from contextlib import contextmanager
import random
import sys
import time

N = 8
GEMS = "◆●▲■★♥"
COLORS = [51, 214, 83, 141, 227, 197]
ESC = "\033["
RESET = ESC + "0m"
DIRECTIONS = {"w": -N, "s": N, "a": -1, "d": 1}


def adjacent(a, b):
    return abs(a // N - b // N) + abs(a % N - b % N) == 1


def matches(board):
    # Overlapping triples form a set so crosses and long runs score once per gem.
    hits = set()
    for i, gem in enumerate(board):
        for step in (1, N):
            if (i % N if step == 1 else i // N) >= N - 2:
                continue
            if gem == board[i + step] == board[i + 2 * step]:
                hits.update((i, i + step, i + 2 * step))
    return hits


def swap(board, a, b):
    board[a], board[b] = board[b], board[a]


def hint(board):
    # The board is stable here. Each trial must be undone before returning.
    for i in range(N*N):
        for j in (i+1, i+N):
            if j < N*N and adjacent(i, j) and board[i] != board[j]:
                swap(board, i, j)
                ok = matches(board)
                swap(board, i, j)
                if ok:
                    return i, j


def fresh():
    while True:
        board = []
        for i in range(N*N):
            choices = list(range(len(GEMS)))
            if i % N >= 2 and board[-1] == board[-2]:
                choices.remove(board[-1])
            if i >= 2*N and board[-N] == board[-2*N] and board[-N] in choices:
                choices.remove(board[-N])
            board.append(random.choice(choices))
        if hint(board):
            return board


def drop(board, hits):
    for col in range(N):
        kept = [board[i] for i in range(col, N*N, N) if i not in hits]
        board[col::N] = random.choices(range(len(GEMS)), k=N-len(kept)) + kept


def key():
    if os.name != "nt":
        import select
        fd = sys.stdin.fileno()
        # Read bytes directly so buffering cannot hide the rest of an arrow key.
        def read_byte():
            value = os.read(fd, 1)
            if not value:
                raise SystemExit
            return value.decode("latin1")

        k = read_byte()
        if k == "\x1b" and select.select([fd], [], [], .06)[0]:
            prefix = read_byte()
            if prefix in ("[", "O") and select.select([fd], [], [], .06)[0]:
                return {"A":"w", "B":"s", "C":"d", "D":"a"}.get(read_byte(), "")
        return "\r" if k == "\n" else k.lower()

    import msvcrt
    k = msvcrt.getwch()
    if k in ("\x00", "\xe0"):
        return dict(zip("HPKM", "wsad")).get(msvcrt.getwch(), "")
    return k.lower()


def play():
    board = fresh()
    cursor, selected, score, moves = 27, None, 0, 30
    guide = ()
    note = "Line up 3 or more across or down."

    def draw(flash=()):
        lines = ["", "   \033[1;96mG E M   D R I F T" + RESET,
                 f"   Score {score:06}       Moves {moves:02}", ""]
        for row in range(N):
            line = "   "
            for i in range(row*N, row*N+N):
                g = board[i]
                bg = 24 if i == cursor else (236 if (row+i)%2 else 235)
                symbol = GEMS[g]
                if i in flash:
                    tile = " * "
                elif i == selected:
                    tile = "<" + symbol + ">"
                elif i == cursor:
                    tile = "[" + symbol + "]"
                elif i in guide:
                    tile = "(" + symbol + ")"
                else:
                    tile = " " + symbol + " "
                line += f"\033[48;5;{bg};38;5;{COLORS[g]}m{tile} " + RESET
            lines.append(line)
        lines += ["", "   " + note, "", "   Arrows / WASD   Move",
                  "   Space / Enter   Select or swap", "   Esc   Cancel    H   Hint",
                  "   R     Restart   Q   Quit"]
        print(ESC+"H"+(ESC+"K\n").join(lines)+ESC+"J", end="", flush=True)

    while True:
        draw()
        k = key()
        if k == "q":
            return
        if k == "r":
            board, cursor, selected, score, moves, guide = fresh(), 27, None, 0, 30, ()
            note = "New game. Make every move count!"
            continue
        if not moves:
            continue
        if k == "h":
            selected = None
            guide = hint(board)
            cursor = guide[0]
            note = "Swap the [ ] and ( ) gems."
        elif k == "\x1b":
            selected, guide, note = None, (), "Selection cleared."
        elif k in DIRECTIONS:
            dest = cursor + DIRECTIONS[k]
            if 0 <= dest < N*N and adjacent(cursor, dest):
                cursor = dest
        elif k in (" ", "\r"):
            guide = ()
            if cursor == selected:
                selected, note = None, "Selection cleared."
            elif selected is None or not adjacent(cursor, selected):
                selected, note = cursor, "Pick a neighboring gem."
            else:
                a, selected = selected, None
                swap(board, a, cursor)
                hits = matches(board)
                if not hits:
                    swap(board, a, cursor)
                    note = "No match. Move refunded."
                    continue
                moves -= 1
                chain = gained = 0
                while hits:
                    chain += 1
                    points = 10 * len(hits) * chain
                    score += points
                    gained += points
                    note = f"Chain x{chain}   +{points}"
                    draw(hits)
                    time.sleep(.24)
                    drop(board, hits)
                    hits = matches(board)
                note = f"+{gained} points   Chain x{chain}"
                if not moves:
                    note = f"Final score {score}   R to replay"
                elif not hint(board):
                    board = fresh()
                    note = "No swaps left. Board refreshed."


@contextmanager
def terminal():
    if os.name != "nt":
        import termios
        import tty
        fd = sys.stdin.fileno()
        saved = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            yield
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, saved)
        return

    import ctypes
    kernel = ctypes.WinDLL("kernel32")
    kernel.GetStdHandle.restype = ctypes.c_void_p
    handle = ctypes.c_void_p(kernel.GetStdHandle(-11))
    mode = ctypes.c_ulong()
    if not kernel.GetConsoleMode(handle, ctypes.byref(mode)) or not kernel.SetConsoleMode(handle, mode.value | 4):
        sys.exit("Open Play.cmd in Windows Terminal.")
    try:
        yield
    finally:
        kernel.SetConsoleMode(handle, mode.value)


if __name__ == "__main__":
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("Run Gem Drift in an interactive terminal.")
    with terminal():
        try:
            print("\033[?1049h\033[?25l\033[2J", end="")
            play()
        except KeyboardInterrupt:
            pass
        finally:
            print("\033[0m\033[?25h\033[?1049l", end="", flush=True)
