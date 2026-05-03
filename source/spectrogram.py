import numpy as np
import scipy.io.wavfile as wav
from pathlib import Path
import matplotlib.pyplot as plt

root_path   = Path(__file__).parent.parent.resolve()
output_path = root_path / "output"
c_path      = root_path / "assets" / "RIR_2_t.wav"

samplerate  = 44100
window_size = 4096
hop_size    = 512


def spectrogram():
    frequency = np.fft.rfftfreq(window_size, 1 / samplerate)
    level = []

    _, room = wav.read(c_path)
    room = room.astype(np.float32)
    room /= np.max(np.abs(room))

    # reference magnitude from full-impulse FFT
    ref_magnitude = np.max(np.abs(np.fft.rfft(room)))

    for start in range(0, len(room) - window_size, hop_size):
        window = room[start:start + window_size] * np.hanning(window_size)
        magnitude = np.abs(np.fft.rfft(window))
        level.append(20 * np.log10((magnitude + 1e-12) / ref_magnitude))

    level = np.array(level).T

    plt.figure(figsize=(10, 6))
    im = plt.imshow(level, origin='lower', aspect='auto',
                    extent=[0, len(room) / samplerate, frequency[0], frequency[-1]],
                    cmap='inferno', vmin=-100, vmax=0)

    plt.colorbar(im, label='Level (dB)')
    plt.xlabel('Time [s]')
    plt.ylabel('Frequency [Hz]')
    plt.title('Spectrogram – RIR_2_t.wav')
    plt.yscale('log')
    plt.ylim(20, samplerate / 2)

    ticks = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
    plt.yticks(ticks, labels=[str(t) for t in ticks])

    png = output_path / "RIR_2_t.wav_Spectrogram.png"
    plt.savefig(png, dpi=300)
    print(f"Saved → {png}")
    plt.show()
    plt.close()


if __name__ == '__main__':
    spectrogram()
