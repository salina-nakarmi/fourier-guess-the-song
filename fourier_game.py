# fourier_game.py
import numpy as np
import gradio as gr
from scipy.io import wavfile
import matplotlib.pyplot as plt
import os

# --------------------------
# 1. FFT IMPLEMENTATION
# --------------------------
def custom_fft(x):
    """Your DFT/FFT implementation"""
    N = len(x)
    X = np.zeros(N, dtype=complex)
    for k in range(N):
        for n in range(N):
            X[k] += x[n] * np.exp(-2j * np.pi * k * n / N)
    return X

# --------------------------
# 2. AUDIO PROCESSING
# --------------------------
def load_audio(file_path):
    """Robust audio loading"""
    try:
        sr, data = wavfile.read(file_path)
        if data.ndim > 1:  # Convert stereo to mono
            data = data.mean(axis=1)
        return data.astype(np.float32), sr
    except Exception as e:
        print(f"Error loading {file_path}: {str(e)}")
        return None, None

def distort_audio(audio, sr, cutoff):
    """Frequency domain distortion"""
    spectrum = custom_fft(audio)
    freqs = np.fft.fftfreq(len(spectrum), 1/sr)
    spectrum[(np.abs(freqs) < cutoff)] = 0
    return np.real(np.fft.ifft(spectrum))

# --------------------------
# 3. GAME LOGIC
# --------------------------
class SongGame:
    def __init__(self):
        self.samples_dir = "samples"
        self.songs = self._discover_songs()
        
    def _discover_songs(self):
        """Find all WAV files in samples directory"""
        if not os.path.exists(self.samples_dir):
            os.makedirs(self.samples_dir)
            print(f"Created {self.samples_dir} directory. Add some WAV files!")
        return [f[:-4] for f in os.listdir(self.samples_dir) if f.endswith('.wav')]

    def create_challenge(self, song_name, difficulty):
        """Generate distorted audio clip"""
        audio_path = os.path.join(self.samples_dir, f"{song_name}.wav")
        audio, sr = load_audio(audio_path)
        if audio is None:
            return (None, None), (None, None)
        
        distorted = distort_audio(audio, sr, 1000*difficulty)
        return (audio, sr), (distorted, sr)

# --------------------------
# 4. GRADIO INTERFACE
# --------------------------
game = SongGame()

with gr.Blocks(title="Fourier Song Challenge") as app:
    gr.Markdown("# 🎵 Fourier Song Challenge")
    gr.Markdown("Guess the song from its frequency-distorted version!")
    
    with gr.Row():
        song_dropdown = gr.Dropdown(
            game.songs, 
            label="Select Song",
            interactive=True
        )
        difficulty_slider = gr.Slider(
            0.1, 1.0, 
            value=0.5, 
            label="Distortion Level",
            step=0.1
        )
    
    generate_btn = gr.Button("Generate Challenge", variant="primary")
    
    with gr.Row():
        original_audio = gr.Audio(
            label="Original (reveal after guess)",
            visible=False,
            interactive=False
        )
        distorted_audio = gr.Audio(
            label="Distorted Version",
            interactive=False
        )
    
    generate_btn.click(
        fn=game.create_challenge,
        inputs=[song_dropdown, difficulty_slider],
        outputs=[original_audio, distorted_audio]
    )

if __name__ == "__main__":
    try:
        app.launch(share=False, server_port=7860)
    except Exception as e:
        print(f"Error launching app: {e}")
        print("Try: pip install --upgrade gradio setuptools")