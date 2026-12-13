"""Render explainer.html to MP4. Usage: uv run --with playwright --with numpy render.py [--stills t1,t2 outdir]"""
import sys, subprocess, pathlib, wave, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent.resolve(); FPS, DUR, N = 30, 30, 10

def shoot(job):
    times, out = job
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto((HERE / "explainer.html").as_uri()); pg.evaluate("document.fonts.ready")
        for i, t in times:
            pg.evaluate("t=>render(t)", t); pg.screenshot(path=f"{out}/{i:05d}.png")
        b.close()

def music(path):
    sr = 44100; x = np.zeros(sr * DUR); rng = np.random.default_rng(1)
    def add(t, f, d, g, dec):
        n = int(sr * d); s = int(t * sr); n = min(n, len(x) - s)
        if n <= 0: return
        tt = np.arange(n) / sr; env = np.exp(-tt * dec) * np.minimum(1, tt / .006)
        x[s:s+n] += g * env * (np.sin(2*np.pi*f*tt) + .3*np.sin(4*np.pi*f*tt) * np.exp(-tt*8))
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [(57,60,64,67), (53,57,60,64), (48,55,60,64), (55,59,62,67)]
    beat = .5
    for i in range(int(DUR / beat) - 4):
        c = chords[(i // 4) % 4]; t = i * beat
        if i % 4 == 0: add(t, hz(c[0] - 12), 2.2, .16, 1.6)
        add(t, hz(c[i % 4] + 12), .9, .07, 5)
        if i >= 16: add(t + .25, hz(c[(i + 2) % 4] + 12), .7, .045, 6)
    for n in (60, 64, 67, 72): add(DUR - 2, hz(n), 2, .08, 1.8)
    for t in (6.45,): add(t, 85, .3, .5, 16)
    for t in (17.2, 19.4, 21.7): add(t, 1250, .06, .12, 70)
    x *= np.minimum(1, (DUR - np.arange(len(x)) / sr) / .8); x *= .6 / np.abs(x).max()
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    if sys.argv[1:2] == ["--stills"]:
        shoot(([(round(float(t) * 100), float(t)) for t in sys.argv[2].split(",")], sys.argv[3])); sys.exit()
    with tempfile.TemporaryDirectory() as d:
        fr = [(i, i / FPS) for i in range(FPS * DUR)]
        with ProcessPoolExecutor(N) as ex: list(ex.map(shoot, [(fr[j::N], d) for j in range(N)]))
        music(f"{d}/m.wav")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{d}/%05d.png","-i",f"{d}/m.wav","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart","-shortest",str(HERE/"open-model-irl-explainer.mp4")],check=True)
