# 💎 Gem Drift

[Play Gem Drift in your browser on itch.io](https://foundryworks.itch.io/gem-drift) · [Read the Gem Drift story on Foundry Log](https://foundrylog.blogspot.com/2026/12/gem-drift-little-arcade-game-that.html)

You opened a terminal to get some work done. Unfortunately, there are now 64 gems in it.

Swap neighbors, line up three or more matching gems across or down, and see how much trouble gravity can cause in **30 moves**. No timer. Take all afternoon. We won’t tell.

<img src="game.png" width="650" alt="Gem Drift opening board with 30 moves left. The third row ends in a heart, a diamond and two more hearts.">

**Spot the move** — Can you make three hearts in the third row with one swap?

<details>
<summary>Give me a hint</summary>

On the third row, slide the heart in column five one space to the right. The last three hearts line up. Now look at the diamond you just moved. You made a vertical triple, too!

</details>

## Play in your browser

[Launch Gem Drift on itch.io](https://foundryworks.itch.io/gem-drift) and select **New Game**. Click or tap two neighboring gems, or use the arrow keys and Space. Use **Menu** to pause. Browser scores and sound settings are local to that browser and separate from your terminal scores. Blocking storage can limit them to the current session.

For offline browser play, open [web/index.html](web/index.html) from a local copy. The same file runs on itch.io without a build step or external assets.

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

## Free play

Use **↑ / ↓** or **W / S** and press **Enter** or **Space** to choose **New Game**, **High Scores**, **Sound**, or **Quit**. Press **Esc** to leave the score table.

Mid-round snack break? Press **M** to return to the title screen. **Resume** keeps your board and moves intact while the game is open. **New Game** replaces the current round.

## Sound check

Select **SOUND: ON** on the title screen and press **Enter** or **Space** to mute. Select it again to bring back the bleeps. Sound starts on, and the game remembers your choice across launches. Press **M** mid-round to change it, then choose **Resume**.

Listen for the rising notes when a match turns into a cascade and the little victory tune when you make the top ten. The game generates all eight effects from scratch. Keep `arcade_sound.py` beside `GemDrift.py`.

Windows uses its built-in audio support. Linux uses the first available player in this list — `paplay`, `aplay`, `pw-play`, or `ffplay`. WSL can use Windows PowerShell when none are installed. Without a working audio player the game still runs silently.

## Your first swap

Move the blue cursor to a gem and press **Space**. Move one square up, down, left, or right and press **Space** again. If nothing matches, the gems snap back and you keep your move.

| Keys | Action |
| --- | --- |
| Arrows or WASD | Move the cursor |
| Space or Enter | Select a gem or finish a swap |
| Esc | Cancel selection |
| T | Toggle the top ten |
| H | Show a possible swap for free |
| M | Return to the title screen |
| R | Restart immediately |
| Q | Quit |

## Let gravity do the work

Each gem clears for 10 points. If falling gems make another match, that wave pays double. The next pays triple, and so on until the board settles.

Three gems, then four more on the drop? That’s **30 + 80 = 110 points** for one move.

Our WSL test run scored **1,740**. Think you can beat a script that always takes the first hint?

*Made by Foundry Computing.*

## Can you knock yourself off the podium?

Press **T** to see your local top ten. Press **T** or **Esc** to return to the board. Your selection stays put.

Finish all 30 moves. If you crack the top ten, it's time to put your initials on the board!

Type **three letters** and press **Enter** to save. **Backspace** fixes a typo. **Esc** saves anonymously as `---`. Older scores keep their points and dates and show `---` too.

The leaderboard opens after each round. Earlier scores win ties, so you have to beat tenth place to bump someone off a full board. Quitting or restarting early skips scoring.

Scores and local timestamps live in `~/.gem-drift/scores.db` under your home folder. Windows and WSL keep separate tables. Scores stay on your computer.
