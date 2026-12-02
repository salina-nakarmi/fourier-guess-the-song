from pathlib import Path

import gradio as gr
import librosa
import matplotlib.pyplot as plt
import numpy as np
import os

SAMPLE_RATE = 22_050
MAX_AUDIO_SECONDS = 180
PLOT_POINTS = 6_000
SAMPLES_DIR = Path(__file__).resolve().parents[2] / "samples"


def discover_samples() -> dict[str, Path]:
    if not SAMPLES_DIR.is_dir():
        return {}
    return {
        path.name: path
        for path in SAMPLES_DIR.iterdir()
        if path.is_file()
        and path.suffix.lower() in {".wav", ".mp3", ".ogg", ".flac", ".m4a"}
    }


SAMPLE_PATHS = discover_samples()


def load_audio(file_path: str | Path) -> tuple[np.ndarray, int]:
    """Load a song as mono floating-point audio at a manageable sample rate."""
    audio, sample_rate = librosa.load(
        str(file_path),
        sr=SAMPLE_RATE,
        mono=True,
        duration=MAX_AUDIO_SECONDS + 1,
    )
    if audio.size == 0:
        raise ValueError("The uploaded audio is empty or could not be decoded.")
    if audio.size > sample_rate * MAX_AUDIO_SECONDS:
        raise ValueError(f"Audio must be {MAX_AUDIO_SECONDS} seconds or shorter.")
    if not np.isfinite(audio).all():
        raise ValueError("The audio contains invalid numeric samples.")
    return audio, sample_rate


def distort_audio(audio: np.ndarray, sample_rate: int, cutoff_hz: float) -> np.ndarray:
    """Apply a high-pass filter by removing Fourier bins below the cutoff."""
    if audio.ndim != 1 or audio.size == 0:
        raise ValueError("Audio must be a non-empty mono signal.")
    if sample_rate <= 0:
        raise ValueError("Sample rate must be positive.")
    if not np.isfinite(cutoff_hz) or cutoff_hz < 0:
        raise ValueError("Cutoff frequency must be a non-negative number.")

    spectrum = np.fft.rfft(audio)
    frequencies = np.fft.rfftfreq(audio.size, d=1 / sample_rate)
    spectrum[frequencies < cutoff_hz] = 0
    return np.fft.irfft(spectrum, n=audio.size)


def plot_waveforms(
    original: np.ndarray, distorted: np.ndarray, sample_rate: int
) -> plt.Figure:
    step = max(1, original.size // PLOT_POINTS)
    times = np.arange(0, original.size, step) / sample_rate
    figure, axis = plt.subplots(figsize=(10, 3.4))
    axis.plot(times, original[::step], label="Original", linewidth=0.8, alpha=0.85)
    axis.plot(times, distorted[::step], label="Filtered", linewidth=0.8, alpha=0.8)
    axis.set(title="Waveform · time domain", xlabel="Time (seconds)", ylabel="Amplitude")
    axis.grid(alpha=0.2)
    axis.legend(loc="upper right")
    figure.tight_layout()
    return figure


def plot_spectra(
    original: np.ndarray, distorted: np.ndarray, sample_rate: int, cutoff_hz: float
) -> plt.Figure:
    frequencies = np.fft.rfftfreq(original.size, d=1 / sample_rate)
    original_magnitude = np.abs(np.fft.rfft(original))
    filtered_magnitude = np.abs(np.fft.rfft(distorted))
    reference = max(float(original_magnitude.max()), np.finfo(float).tiny)
    step = max(1, frequencies.size // PLOT_POINTS)

    figure, axis = plt.subplots(figsize=(10, 3.4))
    axis.plot(
        frequencies[::step],
        20 * np.log10(np.maximum(original_magnitude[::step] / reference, 1e-5)),
        label="Original",
        linewidth=0.8,
        alpha=0.85,
    )
    axis.plot(
        frequencies[::step],
        20 * np.log10(np.maximum(filtered_magnitude[::step] / reference, 1e-5)),
        label="Filtered",
        linewidth=0.8,
        alpha=0.85,
    )
    axis.axvline(cutoff_hz, color="#ef4444", linestyle="--", label=f"Cutoff · {cutoff_hz:g} Hz")
    axis.set(
        title="Frequency spectrum · Fourier transform",
        xlabel="Frequency (Hz)",
        ylabel="Magnitude (dB, relative)",
        ylim=(-100, 5),
    )
    axis.grid(alpha=0.2)
    axis.legend(loc="upper right")
    figure.tight_layout()
    return figure


def analyze_audio(
    uploaded_file: str | None,
    sample_name: str | None,
    cutoff_hz: float,
) -> tuple[str, tuple[int, np.ndarray], plt.Figure, plt.Figure, str]:
    """Load, filter, and visualize the uploaded song or selected bundled sample."""
    if uploaded_file:
        file_path = Path(uploaded_file)
    elif sample_name:
        file_path = SAMPLE_PATHS.get(sample_name)
        if file_path is None:
            raise gr.Error("That sample is no longer available. Choose another file.")
    else:
        raise gr.Error("Upload a song or choose one of the bundled samples first.")

    if not file_path.is_file():
        raise gr.Error("The selected audio file is no longer available. Upload it again.")

    try:
        original, sample_rate = load_audio(file_path)
        filtered = distort_audio(original, sample_rate, float(cutoff_hz))
    except ValueError as error:
        raise gr.Error(str(error)) from error

    waveform = plot_waveforms(original, filtered, sample_rate)
    spectrum = plot_spectra(original, filtered, sample_rate, float(cutoff_hz))
    status = (
        f"Filtered at **{cutoff_hz:g} Hz**. The transform removes frequency bins below "
        "the red marker; lower cutoff values preserve more of the original sound. "
        "The plots and filtered preview use mono audio resampled to 22.05 kHz."
    )
    return (
        str(file_path),
        (sample_rate, filtered),
        waveform,
        spectrum,
        status,
    )


def build_app() -> gr.Blocks:
    sample_names = sorted(SAMPLE_PATHS)
    with gr.Blocks(title="Fourier Sound Lab", theme=gr.themes.Soft()) as app:
        gr.Markdown(
            """
            # Fourier Sound Lab
            Explore how a song changes when its low-frequency Fourier components are removed.
            Upload an audio file or try a bundled sample, then adjust the cutoff and compare
            the sound and its plots.
            """
        )
        with gr.Row():
            upload = gr.Audio(
                label="Upload a song",
                sources=["upload"],
                type="filepath",
            )
            sample = gr.Dropdown(
                choices=sample_names,
                value=sample_names[0] if sample_names else None,
                label="Or choose a bundled sample",
                info="An uploaded file takes priority over this selection.",
            )
        cutoff = gr.Slider(
            minimum=0,
            maximum=8_000,
            value=4_000,
            step=100,
            label="High-pass cutoff (Hz)",
            info="Frequencies below this value are removed using the Fourier transform.",
        )
        analyze = gr.Button("Apply filter and compare", variant="primary")
        status = gr.Markdown()

        with gr.Row():
            original_player = gr.Audio(label="Original audio", interactive=False)
            filtered_player = gr.Audio(label="Filtered audio", interactive=False)
        waveform_plot = gr.Plot(label="Waveform comparison")
        spectrum_plot = gr.Plot(label="Fourier spectrum")

        inputs = [upload, sample, cutoff]
        outputs = [
            original_player,
            filtered_player,
            waveform_plot,
            spectrum_plot,
            status,
        ]
        analyze.click(fn=analyze_audio, inputs=inputs, outputs=outputs)
        upload.change(fn=analyze_audio, inputs=inputs, outputs=outputs)
        sample.change(fn=analyze_audio, inputs=inputs, outputs=outputs)
        cutoff.release(fn=analyze_audio, inputs=inputs, outputs=outputs)
    return app


def main() -> None:
    server_name = "0.0.0.0" if os.getenv("SPACE_ID") else "127.0.0.1"
    build_app().launch(server_name=server_name, server_port=7860, share=False)