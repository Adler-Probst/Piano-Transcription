import os
import sys
import librosa

# This function attempts to load an audio file and returns the
# waveform and sample rate, meaning the amplitude of the sound and the samples per second respectively.
def load_piano_audio(audio_file_path):
    
    if not os.path.isfile(audio_file_path):
        print(f"Error: Audio file not found at '{audio_file_path}'.")
        sys.exit(1)

    try:
        # Load at 22,050 Hz mono so pitch tracking stays fast and consistent across inputs
        audio_waveform, sample_rate = librosa.load(audio_file_path, sr=22050, mono=True)
    except Exception as error:
        print(f"Error: Could not decode '{audio_file_path}'. ({error})")
        sys.exit(1)

    if len(audio_waveform) == 0:
        print(f"Error: '{audio_file_path}' contains no audio data.")
        sys.exit(1)

    return audio_waveform, sample_rate


HOP_LENGTH = 512

def extract_piano_pitches(audio_waveform, sample_rate):
    """Extract fundamental frequencies (Hz) and voiced note flags from audio."""

    # Covers the range of a standard piano and blocks out any non piano noise
    lowest_piano_hz = librosa.note_to_hz("C2")
    highest_piano_hz = librosa.note_to_hz("C7")

    # uses Librosa's YIN pitch tracking algorithm to create 
    # two arrays: one for the detected frequency and one for whether a note is active at that time
    # This hits two birds with one stone which is simpilier than doing each task seperately.
    detected_frequencies, is_note_active, _ = librosa.pyin(
        audio_waveform,
        fmin=lowest_piano_hz,
        fmax=highest_piano_hz,
        sr=sample_rate,
        hop_length=HOP_LENGTH,
    )
    return detected_frequencies, is_note_active

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_piano_audio>")
        sys.exit(1)

    input_audio_path = sys.argv[1]
    audio_waveform, sample_rate = load_piano_audio(input_audio_path)
    duration_seconds = round(len(audio_waveform) / sample_rate, 2)
    print(f"Loaded '{input_audio_path}' ({duration_seconds}s at {sample_rate} Hz).")
    detected_frequencies, is_note_active = extract_piano_pitches(audio_waveform, sample_rate)

if __name__ == "__main__":
    main()