"""Vlastné syntetické zvuky: kroky (kameň, štrk, tráva, parkety), vietor s vtákmi."""
import numpy as np, wave, os
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/godot/snd/'; SR = 22050; R = np.random.default_rng(2)
def save(n, a): a = a / max(1e-6, np.abs(a).max()) * .8; w = wave.open(O + n, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype('<i2').tobytes()); w.close()
def band(n, lo, hi): f = np.fft.rfft(R.normal(size=n)); q = np.fft.rfftfreq(n, 1 / SR); f *= np.exp(-(np.maximum(0, lo - q) / (lo * .4 + 1)) ** 2 - (np.maximum(0, q - hi) / (hi * .4)) ** 2); x = np.fft.irfft(f, n); return x / x.std()
t = np.arange(int(SR * .3)) / SR; E = lambda a, d: np.minimum(1, t / a) * np.exp(-t / d)
for i in range(4):
    p = R.uniform(.85, 1.15); n = len(t); sh = int(SR * R.uniform(.05, .08)); toe = lambda x, k: x + k * np.concatenate([np.zeros(sh), x[:-sh]])
    save(f'kamen{i}.wav', toe(band(n, 250 * p, 1800 * p) * E(.001, .018) + .8 * np.sin(2 * np.pi * 110 * p * t) * E(.001, .03), .5))
    save(f'parkety{i}.wav', toe(band(n, 90 * p, 700 * p) * E(.002, .03) + 1.2 * np.sin(2 * np.pi * 85 * p * t) * E(.002, .05), .4))
    g = np.zeros(n)
    for _ in range(45): k = R.integers(0, int(n * .55)); m = min(n - k, 300); g[k:k + m] += band(300, 1500, 6000)[:m] * np.exp(-np.arange(m) / R.uniform(15, 70)) * R.uniform(.2, 1)
    save(f'strk{i}.wav', g * E(.008, .1)); save(f'trava{i}.wav', band(n, 900, 4500) * E(.03, .06))
n = SR * 24; x = np.arange(n) / SR; k = lambda s: .5 + .5 * np.sin(2 * np.pi * s / 24 * x + s); v = band(n, 80, 420) * (.5 + .5 * k(2) * k(3)) * .5 + band(n, 1500, 4500) * .07 * k(5)
for _ in range(26):
    s = R.uniform(0, 22); f = R.uniform(2600, 5200); a = R.uniform(.12, .5)
    for j in range(R.integers(2, 7)): i0 = int((s + j * R.uniform(.11, .2)) * SR); m = int(SR * R.uniform(.05, .11)); m = min(m, n - i0); u = np.arange(max(m, 0)) / SR; v[i0:i0 + m] += a * np.sin(2 * np.pi * (f * u + R.uniform(-9000, 9000) * u * u)) * np.sin(np.pi * np.arange(m) / m) ** 2
save('vonku.wav', v); save('vnutri.wav', band(n, 50, 160) * (.7 + .3 * k(3)))
