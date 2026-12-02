****---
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

<a target="_blank" href="https://huggingface.co/spaces/starqk/fourier-guess-the-song">
  <img src="https://img.shields.io/badge/Live%20Demo-Hugging%20Face%20Spaces-FFD21E?logo=huggingface&logoColor=000" alt="Open in Huggingface Space"/>
</a>

**Try it live in your browser:** [https://huggingface.co/spaces/starqk/fourier-guess-the-song](https://huggingface.co/spaces/starqk/fourier-guess-the-song)

An interactive audio project exploring how frequency components shape the sounds we hear. Upload a song or choose a bundled sample, remove part of its frequency spectrum, and visually compare the original and filtered audio.

## Project Background & Mathematics

This project bridges Fourier mathematics and music by decomposing complex waveforms into simpler oscillations. 

* **Fourier Series & DFT:** Periodic signals can be modeled as sums of sine and cosine waves. Because digital audio is finite, the app utilizes the discrete Fourier transform (DFT) and NumPy's fast Fourier transform (FFT) to process frequency bins before applying an inverse real FFT to reconstruct the audio.
* **Applications:** Beyond audio filtering, Fourier methods power wireless communications, image processing (blurring/compression), medical MRI reconstruction, and structural engineering analysis.

## Core Functionality

1. **Audio Prep:** Loads an uploaded song or sample from `samples/`, converts it to mono, and resamples to 22.05 kHz (3-minute limit; WAV recommended).
2. **Filtering:** Computes the real FFT and zeroes out frequency bins below a chosen high-pass cutoff ($|f| < \text{cutoff}$) via a sharp frequency mask.
3. **Visualization:** Displays audio players, overlaid time-domain waveforms, and frequency spectra marking the cutoff line. *(Note: This is an educational tool rather than a professional studio equalizer).*

## Local Setup & Testing

**Option 1: Using `uv` (Python 3.11+ required)**
```powershell
python -m pip install uv
uv sync
uv run fourier-guess-the-song
```
Open `http://127.0.0.1:7860` in your browser.

**Option 2: Standard pip**
```powershell
python fourier_game.py
```

**Running Tests**
```powershell
uv run python -m unittest discover -s tests
```
