import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
N = 9 * SR
rng = np.random.default_rng(7)
dry = np.zeros((N, 2))
send = np.zeros((N, 2))

def tt(d):
    return np.arange(int(d * SR)) / SR

def filt(x, f, kind, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x, axis=0)

def noise(n, lo, hi):
    x = filt(rng.standard_normal(n), [lo, hi], 'bandpass')
    return x / (np.std(x) + 1e-12)

def place(sig, t, gain=1.0, pan=0.0, rev=0.15):
    i = int(t * SR)
    n = min(len(sig), N - i)
    a = (np.broadcast_to(pan, len(sig))[:n] + 1) * np.pi / 4
    st = np.stack([np.cos(a), np.sin(a)], 1) * sig[:n, None] * gain
    dry[i:i+n] += st
    send[i:i+n] += st * rev

def fade(x, a=0.002, b=0.01):
    na, nb = int(a * SR), int(b * SR)
    x[:na] *= np.linspace(0, 1, na)
    x[-nb:] *= np.linspace(1, 0, nb)
    return x

def clack(t, gain, pan, pitch=1.0, rev=0.2):
    x = tt(0.16)
    y = np.zeros(len(x))
    for f, d, a in [(640, .020, .8), (1180, .014, 1.0), (1870, .010, .7), (2750, .007, .42), (3900, .004, .18)]:
        f *= pitch * rng.uniform(.96, 1.04)
        y += a * np.sin(2*np.pi*f*x + rng.uniform(0, 1)) * np.exp(-x / d)
    y += .22 * noise(len(x), 1200, 6000) * np.exp(-x / .0025)
    y += .55 * np.sin(2*np.pi*185*pitch*x) * np.exp(-x / .028)
    place(fade(y, .0006, .02), t, gain, pan, rev)

# 0.50-1.55: dry ABS layer twist, stick-slip friction following turn speed
x = tt(1.05)
u = x / x[-1]
speed = np.sin(np.pi * u) ** 0.8
grain = filt(np.abs(rng.standard_normal(len(x))), 70, 'lowpass')
grain = (grain / grain.mean()) ** 3
rub = noise(len(x), 700, 3600) * grain * 0.6 + noise(len(x), 250, 900) * 0.5
place(fade(rub * speed, .03, .04), 0.5, 0.035, -0.18 + 0.28 * u, 0.1)
p = 0.53
while p < 1.52:
    s = np.sin(np.pi * (p - 0.5) / 1.05)
    clack(p, 0.022 + 0.035 * s * rng.uniform(.5, 1), -0.18 + 0.28 * (p - .5), rng.uniform(1.15, 1.5), 0.08)
    p += rng.uniform(.045, .09) / (0.5 + s)

# 1.6: clack into place with a tiny rebound
clack(1.600, 0.46, 0.08, 0.95)
clack(1.627, 0.15, 0.11, 1.12)

def motor(t0, t1, gain, pan0, pan1, top=330, far=0.0):
    x = tt(t1 - t0)
    u = x / x[-1]
    v = np.sin(np.pi * u) ** 2          # ease in and out
    v = 0.6 * v + 0.4 * np.clip(np.minimum(u, 1 - u) * 4, 0, 1) ** 2 * (3 - 2*np.clip(np.minimum(u, 1 - u) * 4, 0, 1))
    f = 75 + top * v
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + .38 * np.sin(2*ph + .4) + .17 * np.sin(3*ph) + .07 * np.sin(5.02*ph)
    steps = 1 + 0.22 * np.sin(ph * 0.5)
    air = noise(len(x), 500, 2800) * (0.8 + 0.2*np.sin(ph))
    rail = noise(len(x), 110, 650)
    y = (0.55 * tone * steps + 0.16 * air + 0.34 * rail) * v ** 0.7
    y = filt(y, 3000, 'lowpass') * (1 - far * u)
    place(fade(y, .03, .06), t0, gain, pan0 + (pan1 - pan0) * (3*u*u - 2*u*u*u), 0.18)

# 2.3-5.5: pick up, carry, fine approach, click home
clack(2.30, 0.07, -0.6, 1.25)
motor(2.34, 4.22, 0.095, -0.6, 0.18, 340)
motor(4.30, 5.05, 0.065, 0.18, 0.32, 210)
motor(5.04, 5.24, 0.030, 0.32, 0.33, 130)
clack(5.250, 0.34, 0.33, 1.05)
clack(5.274, 0.10, 0.34, 1.3)
motor(5.31, 5.52, 0.025, 0.33, 0.30, 150)

# 6.0: vacuum release, soft valve and breathy exhale
clack(6.000, 0.085, 0.32, 0.8)
x = tt(0.55)
env = (1 - np.exp(-x / .012)) * np.exp(-x / .13)
mix = np.exp(-x / .15)
hiss = noise(len(x), 1400, 5200) * mix + noise(len(x), 400, 1500) * (1 - mix * .6)
place(fade(hiss * env, .004, .08), 6.015, 0.065, 0.32, 0.2)

# 6.45-7.5: slide away, receding right
motor(6.45, 7.52, 0.085, 0.32, 0.85, 300, far=0.6)
clack(7.49, 0.035, 0.8, 0.85, 0.4)

# warm marimba: C major add9 motif, opening and resolving
def marimba(t, midi, vel, pan):
    f = 440 * 2 ** ((midi - 69) / 12)
    x = tt(min(1.8, 9 - t))
    d = 0.55 * (261.6 / f) ** 0.5
    y = (np.sin(2*np.pi*f*x) * np.exp(-x / d)
         + .18 * np.sin(2*np.pi*f*3.93*x) * np.exp(-x / .07)
         + .12 * np.sin(2*np.pi*f*2*x) * np.exp(-x / (d * .4)))
    y += .05 * noise(len(x), 300, 1800) * np.exp(-x / .006)
    place(fade(y, .006, .15), t, vel, pan, 0.45)

for t, m, v in [(0.05, 48, .075), (0.10, 64, .060), (0.34, 67, .055), (0.62, 74, .040),
                (1.82, 72, .045), (2.08, 67, .032),
                (3.20, 57, .030), (4.40, 53, .032),
                (5.42, 64, .040), (5.66, 67, .045),
                (7.40, 48, .070), (7.45, 64, .055), (7.68, 67, .055), (7.91, 74, .050), (8.18, 72, .065)]:
    marimba(t, m, v, (m - 64) / 40)

# intimate walnut room: short dark stereo reverb plus quiet room tone
x = tt(0.5)
ir = np.stack([noise(len(x), 180, 4200) for _ in range(2)], 1) * np.exp(-x / .085)[:, None]
ir[:int(.009 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
room = np.stack([noise(N, 60, 700) for _ in range(2)], 1) * 0.0022
mix = dry + 0.8 * wet + room

mix = filt(mix, 35, 'highpass')
mix = filt(mix, 9500, 'lowpass')
fi, fo = int(.08 * SR), int(.55 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
k = np.max(np.abs(mix)) * 1.3
mix = np.tanh(mix / k)
mix *= 10 ** (-1.4 / 20) / np.max(np.abs(mix))
pcm = np.round(mix * 32767).astype('<i2')
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
