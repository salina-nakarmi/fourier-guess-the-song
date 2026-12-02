---
title: Fourier Sound Lab
emoji: 🎵
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 6.32.0
python_version: 3.11
app_file: fourier_game.py
---


# Fourier Sound Lab

An interactive audio project exploring how frequency components shape the
sounds we hear. Upload a song or choose a bundled sample, remove part of its
frequency spectrum, then compare the original and filtered audio visually.

## Project background

This project was built to connect Fourier mathematics with a familiar signal:
music. Instead of treating a song as one complicated waveform, Fourier analysis
lets us describe it as a combination of simpler oscillations at different
frequencies. The app makes that idea tangible by showing the waveform and
frequency spectrum before and after a filter is applied.

## Fourier series, briefly

A periodic signal can be represented as a sum of sine and cosine waves. In a
common form, its Fourier series is

```text
f(t) = a0/2 + sum(n=1..infinity)[an*cos(2*pi*n*t/T) + bn*sin(2*pi*n*t/T)]
```

Each term describes a frequency and its contribution to the overall shape.
Changing or removing terms changes the signal that the sum reconstructs.

Digital audio is sampled and finite, so this app uses the **discrete Fourier
transform (DFT)** to represent the samples as frequency bins. The **fast Fourier
transform (FFT)** is an efficient algorithm for computing that transform. For a
real audio signal, the app uses NumPy's real FFT, modifies the frequency bins,
then applies the inverse real FFT to return to audio samples.

## Where Fourier methods are used

- **Audio:** equalizers, high- and low-pass filters, noise reduction, pitch and
  timbre analysis, and audio compression.
- **Wireless and communications:** analyzing signal bandwidth, separating
  frequency channels, and designing modulation and filtering systems.
- **Images:** blurring and sharpening, removing periodic noise, and frequency-
  domain image compression.
- **Medical imaging:** MRI scanners use Fourier methods to reconstruct images
  from measured frequency-domain data.
- **Engineering and science:** finding resonant frequencies in vibration and
  structural measurements, and solving wave, heat, and other periodic systems.

These are related applications of Fourier analysis; this small project focuses
on audio filtering and visualization rather than implementing each application.

## What this project does

1. Loads an uploaded song or a WAV file from `samples/`, converts it to mono,
   and resamples it to 22.05 kHz.
2. Computes the real FFT of the audio.
3. Removes bins below the selected high-pass cutoff by setting their
   coefficients to zero.
4. Applies the inverse real FFT to create the filtered audio.
5. Shows audio players, an overlaid time-domain waveform, and an overlaid
   frequency spectrum. The spectrum marks the cutoff frequency.

The filtering rule is

```text
X_filtered(f) = 0, when |f| < cutoff
X_filtered(f) = X(f), otherwise
```

This is a simple, sharp frequency mask intended for learning. It is not a
professional equalizer or a complete audio-restoration system. The app currently
plots the waveform and spectrum; it does not display an animated or
component-by-component Fourier-series reconstruction.

## Run locally

Requires Python 3.11 or newer. From the project directory:

```powershell
python -m pip install uv
uv sync
uv run fourier-guess-the-song
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860) in your browser.

Alternatively, install the pinned packages in `requirements.txt` and run:

```powershell
python fourier_game.py
```

WAV is recommended. Other audio formats depend on the decoders available in the
Python environment. Audio files are limited to three minutes. The included
samples are for trying the application; before publishing a Space, make sure
you have permission to share any audio you upload or include.

## Tests

```powershell
uv run python -m unittest discover -s tests
```


