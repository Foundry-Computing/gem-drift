"""Short original pulse-wave effects, generated in memory without asset files."""
import base64
import io
import os
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import wave


# Each entry contains the note length in milliseconds and the pitches in Hz.
NOTES = {
    "menu": (32, (660,)),
    "select": (38, (523, 784)),
    "start": (65, (392, 523, 659, 1047)),
    "miss": (60, (247, 165)),
    "match": (48, (659, 988, 1319)),
    "chain": (44, (784, 988, 1175, 1568)),
    "record": (78, (523, 659, 784, 1047, 784, 1319)),
    "end": (85, (784, 659, 523, 392)),
}


def synth(name):
    """Mono unsigned PCM with a short attack and release to soften clicks."""
    ms, pitches = NOTES[name]
    samples = ms * 16
    data = bytearray()
    for hz in pitches:
        for i in range(samples):
            level = 18 * min(1, i / 48, (samples - i) / 160)
            data.append(128 + int(level if i * hz % 16000 < 8000 else -level))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((1, 1, 16000, 0, "NONE", ""))
        wav.writeframes(data)
    return buf.getvalue()


# WSL without a Linux player can use one Windows audio process per session.
# Only generated WAV data crosses stdin. Closing the pipe ends the helper.
WSL_PLAYER = """
$ErrorActionPreference = 'Stop'
while ($null -ne ($line = [Console]::ReadLine())) {
    $stream = [IO.MemoryStream]::new([Convert]::FromBase64String($line))
    $sound = [System.Media.SoundPlayer]::new($stream)
    try { $sound.PlaySync() }
    finally { $sound.Dispose(); $stream.Dispose() }
}
"""


class ArcadeSound:
    def __init__(self):
        self.flag = Path.home() / ".gem-drift" / "muted"
        self.enabled = not self.flag.exists()
        self.warning = ""
        self.pending = queue.Queue(maxsize=1)
        self.worker = None
        self.helper = None
        self.player = None
        if os.name != "nt":
            for command in (["paplay", "--raw", "--format=u8", "--rate=16000", "--channels=1"],
                            ["aplay", "-q"], ["pw-play", "-"], ["ffplay", "-nodisp", "-autoexit", "-"]):
                if shutil.which(command[0]):
                    self.player = command
                    break
            if not self.player and "microsoft" in os.uname().release.lower():
                self.bridge = shutil.which("powershell.exe")
            else:
                self.bridge = None

    def toggle(self):
        self.enabled = not self.enabled
        self.warning = ""
        try:
            if self.enabled:
                self.flag.unlink(missing_ok=True)
            else:
                self.flag.parent.mkdir(exist_ok=True)
                self.flag.touch()
        except OSError:
            self.warning = "Sound setting not saved"
        if self.enabled:
            self.play("select")

    def play(self, name):
        if not self.enabled:
            return
        if self.worker is None:
            self.worker = threading.Thread(target=self.run, daemon=True)
            self.worker.start()
        # Keep only the newest queued effect during rapid input.
        try:
            self.pending.get_nowait()
        except queue.Empty:
            pass
        self.pending.put_nowait(name)

    def run(self):
        while True:
            name = self.pending.get()
            if not self.enabled:
                continue
            try:
                self.output(synth(name))
            except (OSError, RuntimeError, subprocess.SubprocessError):
                self.warning = "Audio unavailable"

    def output(self, data):
        if os.name == "nt":
            import winsound
            winsound.PlaySound(data, winsound.SND_MEMORY | winsound.SND_NODEFAULT)
        elif self.player:
            # paplay receives raw PCM. Other players parse the WAV header.
            payload = data[44:] if self.player[0] == "paplay" else data
            subprocess.run(self.player, input=payload, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, check=True, timeout=3)
        elif self.bridge:
            if self.helper is None or self.helper.poll() is not None:
                self.helper = subprocess.Popen(
                    [self.bridge, "-NoProfile", "-NonInteractive", "-Command", WSL_PLAYER],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.helper.stdin.write(base64.b64encode(data) + b"\n")
            self.helper.stdin.flush()
        else:
            raise RuntimeError("No audio player available")
