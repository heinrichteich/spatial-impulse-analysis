import pathlib
import numpy as np
import librosa
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, MultipleLocator

ROOT   = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
OUT    = ROOT / "output"
OUT.mkdir(exist_ok=True)

_XTICKS = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
_XFMT   = FuncFormatter(lambda x, _: f"{int(x / 1000)} k" if x >= 1000 else f"{int(x)}")


def _plot_response(freqs, data, color, title, out_path):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(freqs, data, color=color, lw=1.2)
    ax.set_xscale("log")
    ax.set_xlim(20, 20000)
    ax.xaxis.set_major_locator(FixedLocator(_XTICKS))
    ax.xaxis.set_major_formatter(_XFMT)
    ax.set_xlabel("Frequency [Hz]")
    ax.set_ylim(-60, 5)
    ax.set_ylabel("Level [dB re. max]")
    ax.yaxis.set_major_locator(MultipleLocator(10))
    ax.yaxis.set_minor_locator(MultipleLocator(5))
    ax.grid(which="both", color="#666", alpha=0.3, ls="-")
    ax.set_title(title, pad=10)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    print("Saved →", out_path)
    plt.show()
    plt.close(fig)
    return out_path


def generate_amplitude_response(
        wav_path: pathlib.Path | str = ASSETS / "RIR_2_t.wav",
        sr: int = 44100,
        smoothing: int = 5,
    ):
    wav = pathlib.Path(wav_path)
    if not wav.exists():
        raise FileNotFoundError(wav)

    y, _ = librosa.load(wav, sr=sr, mono=True)

    N, hop = 4096, 2048
    window = librosa.filters.get_window("hann", N, fftbins=True)
    S = librosa.stft(y, n_fft=N, hop_length=hop, window=window, center=False)

    mag_db = librosa.amplitude_to_db(np.abs(S), ref=np.max(np.abs(S)))
    resp = mag_db.max(axis=1)

    freqs = librosa.fft_frequencies(sr=sr, n_fft=N)
    mask = (freqs >= 0) & (freqs <= 20000)
    freqs, resp = freqs[mask], resp[mask]

    resp_smooth = np.convolve(resp, np.ones(smoothing) / smoothing, mode="same")

    out_raw = _plot_response(freqs, resp, "#8b0000",
                             "Amplitude Frequency Response – RIR_2_t.wav",
                             OUT / f"{wav.stem}_amplitude_response.png")
    out_smoothed = _plot_response(freqs, resp_smooth, "#006400",
                                  "Amplitude Frequency Response (smoothed) – RIR_2_t.wav",
                                  OUT / f"{wav.stem}_amplitude_response_smoothed.png")

    return out_raw, out_smoothed


if __name__ == '__main__':
    generate_amplitude_response()
