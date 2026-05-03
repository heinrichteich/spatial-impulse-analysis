import numpy as np
import scipy.io.wavfile as wav
from pathlib import Path
import matplotlib.pyplot as plt

root_path   = Path(__file__).parent.parent.resolve()
output_path = root_path / "output"
output_path.mkdir(parents=True, exist_ok=True)

file_name = "RIR_2_t.wav"
c_path    = root_path / "assets" / file_name


def t60():
    samplerate, room = wav.read(c_path)
    room = room.astype(np.float32)
    room /= np.max(np.abs(room))

    energy = room ** 2

    # Schroeder backward integration
    reverse_energy = np.cumsum(energy[::-1])[::-1]
    energy_db = 10 * np.log10(reverse_energy / np.max(reverse_energy))
    time = np.arange(len(energy_db)) / samplerate

    plt.plot(time, energy_db)
    plt.xlabel("Time [s]")
    plt.ylabel("Level [dB re. max]")
    plt.title("Schroeder Decay Curve")
    plt.grid(True)

    png = output_path / f"{file_name}_schroeder.png"
    plt.savefig(png, dpi=300)
    print(f"Saved → {png}")
    plt.show()
    plt.close()

    # T30: decay slope between -5 dB and -35 dB, extrapolated to 60 dB
    high, low = -5, -35
    t30 = (time[np.argmax(energy_db <= high)] - time[np.argmax(energy_db <= low)]) * (60 / (high - low))
    t30_msg = f'T30 ("{file_name}", {high} to {low} dB): {t30:.2f} s'
    print(t30_msg)

    def c50():
        samples = int(0.05 * samplerate)
        val = 10 * np.log10(np.sum(energy[:samples]) / np.sum(energy[samples:]))
        msg = f"C50: {val:.2f} dB"
        print(msg)
        return val, msg

    def c80():
        samples = int(0.08 * samplerate)
        val = 10 * np.log10(np.sum(energy[:samples]) / np.sum(energy[samples:]))
        msg = f"C80: {val:.2f} dB"
        print(msg)
        return val, msg

    c50_val, c50_msg = c50()
    c80_val, c80_msg = c80()

    txt_path = output_path / f"{file_name}_metrics.txt"
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(t30_msg + "\n")
        f.write(c50_msg + "\n")
        f.write(c80_msg + "\n")
    print(f"Saved → {txt_path}")

    return t30, c50_val, c80_val


if __name__ == '__main__':
    t60()
