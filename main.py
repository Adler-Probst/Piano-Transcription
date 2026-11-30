import os
import sys
import librosa


def load_piano_audio(audio_file_path):
    """Validate the input path and load the audio waveform."""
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


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_piano_audio>")
        sys.exit(1)

    input_audio_path = sys.argv[1]
    audio_waveform, sample_rate = load_piano_audio(input_audio_path)
    duration_seconds = round(len(audio_waveform) / sample_rate, 2)
    print(f"Loaded '{input_audio_path}' ({duration_seconds}s at {sample_rate} Hz).")


if __name__ == "__main__":
    main()