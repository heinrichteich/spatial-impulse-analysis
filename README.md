# spatial-impulse-analysis

A Python toolkit for analysing Room Impulse Responses (RIRs). Loads a recorded impulse response, computes key acoustic metrics, and produces visualisations — all from a simple GUI.

## Features

- **Amplitude Frequency Response** — log-scale frequency plot, raw and smoothed
- **Spectrogram** — time-frequency view of the impulse decay
- **Reverberation Time & Clarity** — T30 via Schroeder backward integration, plus C50 and C80 clarity metrics
- **Auralisation / Convolution** — convolves speech and music signals with the RIR; outputs both fully-wet and dry/wet-mix files

All outputs (plots, audio files, metrics) are written to `output/`.

## Usage

```bash
pip install -r requirements.txt
python main.py
```

Pick an analysis from the GUI, or click **Run All Analyses** to run everything in sequence.

## Project structure

```
spatial-impulse-analysis/
├── main.py                            # GUI entry point
├── source/
│   ├── amplitude_frequency_response.py
│   ├── convolver.py
│   ├── reverberation_time.py
│   └── spectrogram.py
├── assets/                            # input audio files
├── output/                            # generated plots, audio, and metrics
└── requirements.txt
```

## Dependencies

- Python 3.10+
- numpy, scipy, matplotlib, librosa, sounddevice
