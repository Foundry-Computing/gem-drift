# 💎 Gem Drift

You opened a terminal to get some work done. Unfortunately, there are now 64 gems in it.

Swap neighbors, line up three or more matching gems across or down, and see how much trouble gravity can cause in **30 moves**. No timer. Take all afternoon. We won’t tell.

<img src="game.png" width="650" alt="Gem Drift opening board with 30 moves left. The third row ends in a heart, a diamond and two more hearts.">

**Spot the move** — Can you make three hearts in the third row with one swap?

<details>
<summary>Give me a hint</summary>

On the third row, slide the heart in column five one space to the right. The last three hearts line up. Now look at the diamond you just moved. You made a vertical triple, too!

</details>

## Play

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

## Your first swap

Move the blue cursor to a gem and press **Space**. Move one square up, down, left, or right and press **Space** again. If nothing matches, the gems snap back and you keep your move.

| Keys | Action |
| --- | --- |
| Arrows or WASD | Move the cursor |
| Space or Enter | Select a gem or finish a swap |
| Esc | Cancel selection |
| T | Toggle the top ten |
| H | Show a possible swap for free |
| R | Restart immediately |
| Q | Quit |

## Let gravity do the work

Each gem clears for 10 points. If falling gems make another match, that wave pays double. The next pays triple, and so on until the board settles.

Three gems, then four more on the drop? That’s **30 + 80 = 110 points** for one move.

Our WSL test run scored **1,740**. Think you can beat a script that always takes the first hint?

*Made by Foundry Computing.*

## Can you knock yourself off the podium?

Press **T** to see your local top ten. Press **T** or **Esc** to return to the board. Your selection stays put.

Finish all 30 moves and the leaderboard opens automatically. The ten highest scores survive restarts, with the earliest round winning a tie. Quitting or restarting a round early earns you nothing but a fresh start.

Scores and local timestamps live in `~/.gem-drift/scores.db` under your home folder. Windows and WSL keep separate tables. Scores stay on your computer.
