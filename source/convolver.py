import numpy as np
import scipy.io.wavfile as wav
from scipy import signal
from pathlib import Path

root_path = Path(__file__).parent.parent.resolve()

samplerate = 44100
dry_wet_ratio = 50

input_files = [
    (root_path / "assets" / "spoken.wav", "spoken"),
    (root_path / "assets" / "multitrack_mix.wav", "music"),
]
c_path = root_path / "assets" / "RIR_2_t.wav"


def to_mono(arr):
    if arr.ndim > 1:
        return arr.mean(axis=1)
    return arr


def convolve():
    def normalise(o):
        o = o / max(abs(o))
        o *= (2 ** 15 - 1)
        return o.astype('int16')

    def mix_dry_wet(i, o, r):
        if len(i) < len(o):
            i = np.pad(i, (0, len(o) - len(i)))
        return normalise(i * (1 - r / 100) + o * (r / 100))

    _, rir = wav.read(c_path)
    rir = to_mono(rir)

    for i_path, tag in input_files:
        _, src = wav.read(i_path)
        src = to_mono(src)

        o_wet = normalise(signal.fftconvolve(src, rir))

        out_wet = root_path / "output" / f"convolved_{tag}_wet.wav"
        wav.write(out_wet, samplerate, o_wet)
        print(f"Saved → {out_wet}")

        out_mix = root_path / "output" / f"convolved_{tag}_ratio_{dry_wet_ratio}.wav"
        wav.write(out_mix, samplerate, mix_dry_wet(src, o_wet, dry_wet_ratio))
        print(f"Saved → {out_mix}")

    return True


if __name__ == '__main__':
    convolve()
