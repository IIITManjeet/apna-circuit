"""The bell that rings at the limit: static/bell.mp3. A file, because iPhones mute sounds made by Web Audio when the silent switch is on."""
import math, struct, subprocess, wave
RATE, EVERY, TIMES = 44100, 1.5, 6
n = int(RATE * (EVERY * TIMES + 0.6)); out = [0.0] * n
for ring in range(TIMES):
    for at in (0, 0.42):
        first = int((ring * EVERY + at) * RATE)
        for ratio, loud, long in ((1, .3, 1.3), (2.76, .16, .8), (5.4, .09, .4), (.5, .14, 1.5)):
            for i in range(min(int(long * RATE), n - first)):
                t = i / RATE; out[first + i] += loud * (.0008 / loud) ** (t / long) * min(1, t / .002) * math.sin(2 * math.pi * 622 * ratio * t)
top = max(map(abs, out))
with wave.open("/tmp/bell.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"".join(struct.pack("<h", int(x / top * 30000)) for x in out))
subprocess.run("ffmpeg -y -loglevel error -i /tmp/bell.wav -b:a 64k apna_circuit/static/bell.mp3", shell=True, check=True)
