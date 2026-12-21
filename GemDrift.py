#!/usr/bin/env python3
"""Gem Drift. Run python3 GemDrift.py on Linux or Play.cmd on Windows."""
import os
from itertools import cycle
import shutil
import textwrap
from arcade_sound import ArcadeSound
import sqlite3
from pathlib import Path
from contextlib import closing
from contextlib import contextmanager
import random
import shutil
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


# Only player requests advance the dialogue. Board checks call hint() silently.
HINT_LINES = (
    "And you're the operator?",
    "I see we've outsourced thinking.",
    "The duck has to explain it?",
    "My visor works. Yours?",
    "That one's on the house.",
    "I'll invoice you in diamonds.",
    "Did you nap through training?",
    "Three claws. Still no thumbs.",
    "Even the bot found that one.",
    "I'll put you down as observing.",
    "I escaped a lab for this?",
    "Try looking at the shiny ones.",
)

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


def key(typing=False, timeout=None):
    if os.name != "nt":
        import select
        fd = sys.stdin.fileno()
        if timeout is not None and not select.select([fd], [], [], timeout)[0]:
            return None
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
                arrow = read_byte()
                return "" if typing else {"A":"w", "B":"s", "C":"d", "D":"a"}.get(arrow, "")
        return "\r" if k == "\n" else k.lower()

    import msvcrt
    if timeout is not None:
        deadline = time.monotonic() + timeout
        while not msvcrt.kbhit():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            time.sleep(min(.01, remaining))
    k = msvcrt.getwch()
    if k in ("\x00", "\xe0"):
        arrow = msvcrt.getwch()
        return "" if typing else dict(zip("HPKM", "wsad")).get(arrow, "")
    return k.lower()


# Advance once per event, never on a redraw or an initials keystroke.
# Vary the opening line without consuming the board's random numbers.
def rotation(lines):
    start = time.time_ns() % len(lines)
    return cycle(lines[start:] + lines[:start])


COMBO_LINES = rotation((
    "You meant to do that, right?",
    "Fine. Gravity had some help.",
    "Show-off. Do it again.",
    "You made physics look clever.",
    "I'd clap. Claws. You get it.",
    "The bot just asked for a hint.",
    "Okay, who trained you?",
    "I blinked. Do that again.",
))
BEST_LINES = rotation((
    "I owe you an apology. Almost.",
    "New record. Act surprised.",
    "Fine. You can wear the crown.",
    "My visor must be glitching.",
    "Best yet. I'll deny I said it.",
    "Great. Now I have to practice.",
    "I checked twice. You did it.",
    "I take back one complaint.",
))
TOP_LINES = rotation((
    "Top ten. I'll alert the lab.",
    "You made the list. Somehow.",
    "Good. My training paid off.",
    "Look at you, nearly famous.",
))


def enter_initials(points, best=False, combo=""):
    praise = next(BEST_LINES) if best else combo or next(TOP_LINES)
    letters = ""
    while True:
        slots = "   ".join(letters.ljust(3, "_"))
        title = "NEW PERSONAL BEST" if best else "TOP TEN"
        lines = ["         \033[93m★  ♛  ★" + RESET if best else "",
                 *("        " + row for row in facet_rows(cheer=True)),
                 "   \033[1;93m★  " + title + "  ★" + RESET,
                 f"   Final score {points}", f" {ESC}93mFacet: {praise}{RESET}", "   ENTER YOUR INITIALS",
                 "", f"       \033[1;96m{slots}{RESET}", "",
                 "   A-Z   Type three letters",
                 "   Backspace   Erase", "   Enter   Save    Esc   Skip"]
        print(ESC+"H"+(ESC+"K\n").join(lines)+ESC+"J", end="", flush=True)
        k = key(typing=True)
        if k == "\x1b":
            return "---"
        if k == "\r" and len(letters) == 3:
            return letters
        if k in ("\x08", "\x7f"):
            letters = letters[:-1]
        elif "a" <= k <= "z" and len(letters) < 3:
            letters += k.upper()


def qualifies(points, rows):
    return len(rows) < 10 or points > rows[-1][0]


def high_scores(points=None, initials="---"):
    """Record finished rounds only. Earlier games win ties."""
    folder = Path.home() / ".gem-drift"
    folder.mkdir(exist_ok=True)
    with closing(sqlite3.connect(str(folder / "scores.db"), timeout=1)) as db, db:
        # Serialize the schema check with upgrades from the original score table.
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY, points INTEGER NOT NULL,
            played TEXT DEFAULT (datetime('now','localtime')))""")
        if "initials" not in {col[1] for col in db.execute("PRAGMA table_info(scores)")}:
            db.execute("ALTER TABLE scores ADD COLUMN initials TEXT NOT NULL DEFAULT '---'")
        if points is not None:
            db.execute("INSERT INTO scores(points, initials) VALUES (?, ?)", (points, initials))
            # Insert and trim together so simultaneous games share one ranking.
            db.execute("""DELETE FROM scores WHERE id NOT IN (
                SELECT id FROM scores ORDER BY points DESC, id LIMIT 10)""")
        return db.execute("""SELECT points, played, initials FROM scores
                             ORDER BY points DESC, id LIMIT 10""").fetchall()


def facet_pose(seconds):
    # One half-cell per step. Stagger blinks independently of the bob.
    height = (0, 1, 2, 1)[int(seconds / .65) % 4]
    blink = any(start <= seconds % 13 < start + .16 for start in (3.12, 8.06, 12.35))
    return height, blink


def facet_rows(offset=0, blink=False, cheer=False):
    # A half block carries two sprite pixels without needing a special font.
    # The visor dims for a blink. Combo mode lights the blades and visor.
    colors = dict(y=226, c=51, o=208, h=197, a=214, k=17, s=249,
                  w=231, r=196, b=60, t=45 if cheer else 252)
    pixels = [
        '  k  sss k   ',
        '  ksswsbkk   ',
        '  sscsssbbbs ',
        ' srrrrrsrk b ',
        ' orrrrsssbkb ',
        ' oooyyybb b y',
        '   yysyyyysyy',
        '  ssryyhhybyy',
        ' tttssyyyysya',
        'tttsbbsrsbba ',
        'tt  ayyyyya  ',
        '     aaaaa   ',
    ]
    if cheer:
        pixels[3] = ' scrwwwsrc b '
        pixels[4] = ' orrwwsssbkb '
        pixels[5] = ' oooyyybb byy'
    elif blink:
        pixels[3] = ' skkkkksrk b '
        pixels[4] = ' okrrksssbkb '
    # A fixed frame protects the menu and name from moving with the duck.
    pixels = [' ' * 13] * offset + pixels + [' ' * 13] * (2 - offset)
    for top, bottom in zip(pixels[::2], pixels[1::2]):
        line = ''
        for a, b in zip(top, bottom):
            if a == b == ' ':
                line += RESET + ' '
            elif a == ' ':
                line += f'{RESET}{ESC}38;5;{colors[b]}m▄'
            else:
                bg = '49' if b == ' ' else f'48;5;{colors[b]}'
                line += f'{ESC}38;5;{colors[a]};{bg}m▀'
        yield line + RESET


# Embed the README story so the two-file terminal distribution works offline.
FACET_FILES = """### Project QUACK

Foundry Research Division • Classified • 1994

Before there was Gem Drift, there was an experiment.

Deep beneath an abandoned electronics manufacturing facility, a small team of Foundry engineers discovered a strange crystalline material capable of storing extraordinary amounts of energy.

They called it Drift Crystal.

When three identical crystals came into contact, they released their stored energy. Sometimes that reaction triggered another. And another.

The engineers called these events cascades.

Unfortunately, nobody could predict them.

### The accidental volunteer

On a particularly uneventful Tuesday afternoon, a junior engineer placed a small yellow rubber duck inside the experimental containment chamber while debugging the crystal alignment software.

His name was Facet.

The engineer went to get coffee.

He forgot about the duck.

At precisely 3:17 PM, the laboratory experienced the largest recorded cascade in its history.

When the smoke cleared, the computers were destroyed, the containment chamber was missing a door, and the rubber duck was staring angrily at the engineering team.

He was alive.

And he was exceptionally good at matching gemstones.

### Project QUACK equipment

Quantum Utility for Advanced Crystal Kinetics

Determined to understand what had happened, Foundry’s researchers developed a specialized containment and crystal manipulation system for Facet.

- Neural Interface Helmet — Processes crystal patterns faster than conventional computers.
- Crimson Optical Visor — Protects his eyes from cascade radiation and identifies matching gemstones.
- Cyan Focus Crystal — Channels the energy that originally brought him to life.
- Triple Extraction Claws — Designed to extract unstable crystals from the containment grid.
- Energy Regulation Harness — Prevents excessive cascade energy from overloading his tiny rubber body.
- Pink Heart — An original factory marking. Facet refuses to have it removed.

As for the hair, nobody knows where that came from.

The research team has stopped asking.

### The escape

After six months of testing, Facet discovered that the laboratory’s security system was powered by three identical red crystals.

This was a significant design oversight.

He escaped eleven seconds later.

### The Gem Drift Protocol

Today, Facet operates independently, traveling between unstable crystal fields and preventing catastrophic chain reactions.

His equipment can sustain exactly 30 crystal manipulations before requiring a recharge.

That’s where you come in.

You’re his remote operator. You identify matches, coordinate extractions and help him stabilize the crystal field.

Every successful cascade generates energy. Every high score earns his respect.

And every time you ask for a hint, he quietly questions your qualifications.

### Classified personnel record

- Name — Facet
- Designation — Q-01
- Species — Rubber duck, technically
- Height — 3.5 inches
- Weight — Classified
- Temperament — Irritable but loyal
- Favorite gemstone — Diamond
- Known weaknesses — Magnets, bubble baths and low battery warnings
- Current status — At large
- Threat level — Considerable for his size

“They gave me three claws and thirty moves. That's twenty-seven more moves than I need.”
— Facet"""


def read_files():
    offset = 0
    while True:
        cols, rows = shutil.get_terminal_size()
        width = max(12, min(cols - 3, 70))
        height = max(1, rows - 5)
        lines = []
        for line in FACET_FILES.splitlines():
            lines.extend(textwrap.wrap(line.replace("### ", ""), width) or [""])
        end = max(0, len(lines) - height)
        offset = min(end, max(0, offset))
        page = [f"{ESC}96m THE FACET FILES  {offset+1}-{offset+height}/{len(lines)}{RESET}", ""]
        for line in lines[offset:offset+height]:
            page.append(" " + (f"{ESC}93m{line}{RESET}" if line.startswith("Project QUACK") else line))
        page += ["", " ↑↓ Scroll  ←→ Page  Esc Menu"]
        print(ESC+"H"+(ESC+"K\n").join(page)+ESC+"J", end="", flush=True)
        k = key()
        if k in ("q", "m", "\x1b"):
            return
        offset += {"w": -1, "s": 1, "a": -height, "d": height,
                   " ": height, "\r": height}.get(k, 0)


def draw_title(options, choice, warning, pose):
    # Five rows of pixel lettering fit the same terminal width as the board.
    logo = [
        "███ ███ █   █   ██  ██  ███ ███ ███",
        "█   █   ██ ██   █ █ █ █  █  █    █ ",
        "█ █ ██  █ █ █   █ █ ██   █  ██   █ ",
        "█ █ █   █   █   █ █ █ █  █  █    █ ",
        "███ ███ █   █   ██  █ █ ███ █    █ ",
    ]
    lines = ["       ◆  FOUNDRY COMPUTING  ◆", ""]
    for color, row in zip((51, 45, 81, 141, 213), logo):
        lines.append(f"  {ESC}1;38;5;{color}m{row}{RESET}")
    lines += ["", "      \033[93m★   F R E E   P L A Y   ★" + RESET]
    for index, row in enumerate(facet_rows(*pose)):
        label = options[index] if index < len(options) else ''
        if index == choice:
            label = f"{ESC}30;103m ▶ {label:<15} ◆ {RESET}"
        else:
            label = f"   {label:<18}"
        lines.append(f"  {label}  {row}")
    lines += ["                         FACET", "      ↑ ↓  Move    Enter  Select", "      T  Scores    Q  Quit"]
    if warning:
        lines.append("      " + warning)
    print(ESC+"H"+(ESC+"K\n").join(lines)+ESC+"J", end="", flush=True)


def play():
    sound = ArcadeSound()
    board = None
    title, choice = True, 0
    animation_start = time.monotonic()
    chain = 0
    cursor, selected, score, moves = 27, None, 0, 30
    guide = ()
    combo = ""
    reply = -1
    note = "Line up 3 or more across or down."

    viewing = False
    rows = []
    warning = ""

    def show_scores(points=None):
        nonlocal viewing, rows, warning
        viewing = True
        warning = ""
        try:
            rows = high_scores()
            # Never hold the database lock while waiting for the player.
            if points is not None and qualifies(points, rows):
                sound.play("record")
                best = not rows or points > rows[0][0]
                rows = high_scores(points, enter_initials(points, best, combo))
            elif points is not None:
                sound.play("end")
        except (OSError, RuntimeError, sqlite3.Error):
            rows = []
            warning = "Score not saved." if points is not None else "Scores unavailable."

    def draw(flash=()):
        if viewing:
            lines = ["", "   \033[1;96mG E M   D R I F T   /   TOP 10" + RESET,
                     "" if title else f"   {'Current' if moves else 'Final'} score {score}",
                     "", "    #  Tag   Points   Local date & time"]
            for rank, (points, played, tag) in enumerate(rows, 1):
                lines.append(f"   {rank:2}  {tag}  {points:7,}   {played[:16]}")
            if not rows:
                lines.append("   " + (warning or "Finish a round to claim first!"))
            if not moves and combo and not title:
                lines.append(f" {ESC}93mFacet: {combo}{RESET}")
            if title:
                lines += ["", "   T / Esc   Back to title", "   Q Quit"]
            else:
                lines += ["", "   T / Esc   Back to board", "   R Restart   M Menu   Q Quit"]
            print(ESC+"H"+(ESC+"K\n").join(lines)+ESC+"J", end="", flush=True)
            return
        lines = ["", "   \033[1;96mG E M   D R I F T" + RESET,
                 f"   Score {score:06}       Moves {moves:02}", ""]
        # Keep the board aligned even in a narrow terminal. In compact mode
        # the mini sprite shares the three lines previously used for the title.
        wide = shutil.get_terminal_size().columns >= 54
        cheer = chain >= 3
        if wide:
            card = list(facet_rows(offset=0 if cheer else 2, cheer=cheer))
            card.append(("  ★ x%d! ★" % chain) if cheer else "    FACET")
        else:
            lines[0:2] = ["   GEM DRIFT    \033[37m◢\033[96m◆\033[37m◣\033[91m━" + RESET,
                          "             \033[33m◀\033[91m▀▀\033[93m▄\033[95m♥" + RESET +
                          ("  ★ x%d!" % chain if cheer else "  FACET")]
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
            lines.append(line + ("    " + card[row] if wide else ""))
        line = HINT_LINES[reply] if guide else combo
        aside = f" {ESC}93mFacet: {line}{RESET}" if line else ""
        lines += [aside, "   " + note, "", "   Arrows / WASD   Move",
                  "   Space / Enter   Select or swap", "   Esc   Cancel    H   Hint",
                  "   R     Restart   Q   Quit", "   T     Top 10    M   Menu"]
        print(ESC+"H"+(ESC+"K\n").join(lines)+ESC+"J", end="", flush=True)

    while True:
        if title and not viewing:
            audio = "SOUND: ON" if sound.enabled else "SOUND: OFF"
            options = ["NEW GAME", "HIGH SCORES", audio, "THE FACET FILES", "QUIT"]
            if board is not None and moves:
                options.insert(0, "RESUME")
            # Only wake periodically on the title screen. Gameplay stays blocking.
            previous = None
            while True:
                pose = facet_pose(time.monotonic() - animation_start)
                if pose != previous:
                    draw_title(options, choice, sound.warning, pose)
                    previous = pose
                k = key(timeout=.05)
                if k is not None:
                    break
        else:
            draw()
            k = key()
        if title and not viewing:
            if k in ("w", "s"):
                sound.play("menu")
                choice = (choice + (1 if k == "s" else -1)) % len(options)
                continue
            if k in (" ", "\r"):
                action = options[choice]
                if action == "THE FACET FILES":
                    read_files()
                    continue
                if action == audio:
                    sound.toggle()
                    continue
                if action == "RESUME":
                    title = False
                    continue
                k = {"NEW GAME": "r", "HIGH SCORES": "t", "QUIT": "q"}[action]
            elif k not in ("t", "q"):
                continue
        if k == "q":
            return
        if k == "m" and not title:
            title, viewing, choice = True, False, 0
            continue
        if k == "t" or (viewing and k == "\x1b"):
            if viewing:
                viewing = False
            else:
                show_scores()
            continue
        if viewing and (title or k != "r"):
            continue
        if k == "r":
            chain = 0
            combo = ""
            title = False
            viewing = False
            board, cursor, selected, score, moves, guide = fresh(), 27, None, 0, 30, ()
            sound.play('start')
            note = "New game. Make every move count!"
            continue
        if not moves:
            continue
        if k in ("h", " ", "\r", "\x1b"):
            combo = ""
        if k == "h":
            selected = None
            reply = (reply + 1) % len(HINT_LINES)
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
                sound.play('select')
                selected, note = cursor, "Pick a neighboring gem."
            else:
                a, selected = selected, None
                chain = 0
                swap(board, a, cursor)
                hits = matches(board)
                if not hits:
                    swap(board, a, cursor)
                    sound.play('miss')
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
                    sound.play("match" if chain == 1 else "chain")
                    draw(hits)
                    time.sleep(.24)
                    drop(board, hits)
                    hits = matches(board)
                if chain >= 3:
                    combo = next(COMBO_LINES)
                note = f"+{gained} points   Chain x{chain}"
                if not moves:
                    show_scores(score)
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
