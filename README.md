<!-- foundry-brand:start -->
![Foundry Computing — Gem Drift. 30 moves. No timer. Facet the pixel duck wears a steel helmet with a red visor and cyan diamond.](docs/branding/project-banner.png)

A project by [Foundry Computing](https://github.com/Foundry-Computing) · **IT solutions. Built to last.**

Meet **Facet**, the arcade duck who insists the diamond on his helmet counts toward a match.
<!-- foundry-brand:end -->

# Gem Drift

**[▶ Play on itch.io](https://foundryworks.itch.io/gem-drift)** · [Play inside the Foundry Log story](https://foundrylog.blogspot.com/2026/12/gem-drift-little-arcade-game-that.html) · [Terminal setup](#play-in-a-terminal)

You opened a terminal to get some work done. Unfortunately, there are now 64 gems in it.

Swap neighboring gems to line up three or more across or down. You get **30 moves** and all the time you want. Miss a match? The gems snap back and you keep the move.

<a href="https://foundryworks.itch.io/gem-drift"><img src="docs/screenshots/title.png" width="49%" alt="Play Gem Drift on itch.io. Browser title screen with New Game selected."></a>
<img src="docs/screenshots/board.png" width="49%" alt="Browser board at 440 points with 18 moves left. In column five, a cyan diamond separates the top purple square from two below.">

## Can you spot the next move?

Look at the board above. One swap makes a vertical line of three purple squares. Can you find it before you hit **Hint**?

<details>
<summary>Show the hint and the final score from this round</summary>

In the fifth column, swap the top purple square with the cyan diamond below it. That puts three squares together in rows two through four.

<img src="docs/screenshots/hint.png" width="49%" alt="Dashed outlines mark the two gems to swap at the top of column five.">
<img src="docs/screenshots/score.png" width="49%" alt="The browser high score table shows GEM in first place with 1,200 points.">

The script took the first hint every turn and earned **1,200** in this browser round. In our original WSL test it scored **1,740**. Try beating that without hints.

</details>

## Play in your browser

On itch.io, click **Run game**, then **New Game**. Tap or click a gem and then a neighbor. For offline play, open [web/index.html](web/index.html) from a local copy. The game runs entirely in that file.

| Action | Keyboard | Browser |
| --- | --- | --- |
| Pick a gem and swap | Arrows or WASD, then Space or Enter | Tap two neighbors |
| Cancel a selection | Esc | Tap the selected gem again |
| Get a free hint | H | Hint |
| Check scores | T | Top 10 |
| Pause or change sound | M | Menu |

Choose **Resume** to keep your board while the game is open. **New Game** replaces the current round.

## Let gravity do the work

Each gem earns 10 points. If falling gems make a second match, that wave pays double. The third pays triple, and so on until the board settles. Clear three gems, then four on the drop, and you earn **30 + 80 = 110 points** in one move.

Finish in the top ten and enter three letters for the leaderboard. **Backspace** fixes a typo. **Enter** saves. **Esc** or the browser’s **Skip** button records an anonymous score. Earlier scores win ties.

Browser scores and sound settings stay in that browser. If storage is blocked, they may last only for the session. The terminal edition keeps scores and timestamps in `~/.gem-drift/scores.db`. Windows and WSL have separate tables.

## Play in a terminal

Grab [the ZIP](https://github.com/Foundry-Computing/gem-drift/archive/refs/heads/main.zip) and unzip it, or clone the repo. All you need is Python 3.8+ and a color terminal that displays Unicode. No pip installs.

### Linux and WSL

~~~sh
git clone https://github.com/Foundry-Computing/gem-drift.git
cd gem-drift
python3 GemDrift.py
~~~

Already unzipped it? Open a terminal in the extracted folder and run just the last line.

### Windows

Double-click **Play.cmd** or run **python GemDrift.py** in Windows Terminal.

On the title screen, use **↑ / ↓** or **W / S** and press **Enter** or **Space** to choose an option. During a terminal round, **R** restarts immediately and **Q** quits. Restarting or quitting early skips scoring.

### Bonus puzzle from the terminal

<img src="game.png" width="650" alt="Gem Drift opening board with 30 moves left. The third row ends in a heart, a diamond and two more hearts.">

**Spot the move** — Can you make three hearts in the third row with one swap?

<details>
<summary>Give me a hint</summary>

On the third row, slide the heart in column five one space to the right. The last three hearts line up. Now look at the diamond you just moved. You made a vertical triple, too!

</details>

## Sound check

Select **SOUND: ON** on the title screen and press **Enter** or **Space** to mute. Select it again to bring back the bleeps. Sound starts on, and the game remembers your choice across launches. Press **M** mid-round to change it, then choose **Resume**.

Listen for the rising notes when a match turns into a cascade and the little victory tune when you make the top ten. The game generates all eight effects from scratch. Keep `arcade_sound.py` beside `GemDrift.py`.

Windows uses its built-in audio support. Linux uses the first available player in this list — `paplay`, `aplay`, `pw-play`, or `ffplay`. WSL can use Windows PowerShell when none are installed. Without a working audio player the game still runs silently.
