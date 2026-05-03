import matplotlib
matplotlib.use('TkAgg')

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import warnings

warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")

sys.path.append(os.path.join(os.path.dirname(__file__), 'source'))

from source.convolver import convolve
from source.amplitude_frequency_response import generate_amplitude_response
from source.spectrogram import spectrogram
from source.reverberation_time import t60


class RIRAnalysisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Room Impulse Response Analysis")
        self.root.geometry("900x800")
        self.root.configure(bg='#2b2b2b')

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('Main.TFrame', background='#2b2b2b')
        self.style.configure('Main.TLabel', background='#2b2b2b', foreground='#ffffff', font=('Segoe UI', 10))
        self.style.configure('Title.TLabel', background='#2b2b2b', foreground='#ffffff', font=('Segoe UI', 16, 'bold'))

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, style='Main.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        title = ttk.Label(main_frame, text="Room Impulse Response Analysis", style='Title.TLabel')
        title.pack(pady=(0, 30))

        desc = ttk.Label(
            main_frame,
            text=(
                "Analyse and visualise a measured Room Impulse Response (RIR). "
                "Select an analysis below — results are saved to output/.\n\n"
                "Check the console for status messages."
            ),
            style='Main.TLabel',
            wraplength=800,
            justify='center'
        )
        desc.pack(pady=(0, 20))

        btn_frame = ttk.Frame(main_frame, style='Main.TFrame')
        btn_frame.pack(fill='x', pady=(0, 30))

        self.create_btn(btn_frame, "Amplitude Frequency Response",
                        "Computes and plots the frequency response of the impulse response (raw + smoothed).",
                        self.run_amplitude)
        self.create_btn(btn_frame, "Spectrogram",
                        "Visualises the time-frequency spectrogram of the impulse response.",
                        self.run_spectrogram)
        self.create_btn(btn_frame, "Reverberation Time & Clarity",
                        "Calculates T30, C50, C80 and displays the Schroeder decay curve.",
                        self.run_reverb)
        self.create_btn(btn_frame, "Convolution (Auralisation)",
                        "Convolves speech and music signals with the impulse response.",
                        self.run_convolution)
        self.create_btn(btn_frame, "Run All Analyses",
                        "Runs all analyses in sequence.",
                        self.run_all)

        self.status = ttk.Label(main_frame, text="Ready", style='Main.TLabel')
        self.status.pack(pady=(0, 0))

    def create_btn(self, parent, text, desc, command):
        btn_container = ttk.Frame(parent, style='Main.TFrame')
        btn_container.pack(fill='x', pady=8)

        btn = tk.Button(btn_container,
                        text=text,
                        command=command,
                        bg='#4a90e2',
                        fg='#ffffff',
                        font=('Segoe UI', 10, 'bold'),
                        relief='flat',
                        padx=20,
                        pady=10,
                        cursor='hand2')
        btn.pack(fill='x')

        desc_label = ttk.Label(btn_container, text=desc, style='Main.TLabel',
                               foreground='#cccccc', wraplength=800, justify='left')
        desc_label.pack(pady=(8, 0))

        btn.bind('<Enter>', lambda e: btn.configure(bg='#357abd'))
        btn.bind('<Leave>', lambda e: btn.configure(bg='#4a90e2'))

    def run_analysis(self, func, name):
        self.status.config(text=f"Running {name}...")
        self.root.config(cursor='wait')
        self.root.update()
        try:
            result = func()
            self.complete(name, result)
        except Exception as e:
            self.error(name, str(e))

    def complete(self, name, result=None):
        self.status.config(text=f"{name} complete.")
        self.root.config(cursor='')
        if name.startswith("Reverberation") or name.startswith("Run All"):
            if result:
                t30, c50, c80 = result
                messagebox.showinfo("Reverberation / Clarity", (
                    f"Reverberation Time Results:\n\n"
                    f"T30: {t30:.2f} s\n"
                    f"C50: {c50:.2f} dB\n"
                    f"C80: {c80:.2f} dB\n\n"
                    f"Saved to output/RIR_2_t.wav_metrics.txt"
                ))

    def error(self, name, error_msg):
        self.status.config(text=f"Error in {name}")
        self.root.config(cursor='')
        print(f"✗ Error in {name}: {error_msg}")

    def run_amplitude(self):
        self.run_analysis(generate_amplitude_response, "Amplitude Frequency Response")

    def run_spectrogram(self):
        self.run_analysis(spectrogram, "Spectrogram")

    def run_reverb(self):
        self.run_analysis(t60, "Reverberation Time & Clarity")

    def run_convolution(self):
        self.run_analysis(convolve, "Convolution (Auralisation)")

    def run_all(self):
        def execute_all():
            convolve()
            generate_amplitude_response()
            spectrogram()
            return t60()
        self.run_analysis(execute_all, "Run All Analyses")


def main():
    root = tk.Tk()
    RIRAnalysisApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
