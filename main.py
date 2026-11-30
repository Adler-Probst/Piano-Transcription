import os
import sys
import csv
from datetime import datetime
import librosa
import music21

MIN_CONSECUTIVE_FRAMES = 3 # helps filter out noise rather than sorting through the entire array for a single frame of noise.
DEFAULT_BPM = 120.0 # default beats per minute rather than trying to detect it.
HOP_LENGTH = 512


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

def extract_piano_pitches(audio_waveform, sample_rate):
    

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

def detect_tempo_bpm(audio_waveform, sample_rate):
    estimated_tempo, _ = librosa.beat.beat_track(y=audio_waveform, sr=sample_rate)
    bpm_value = (
        float(estimated_tempo[0])
        if hasattr(estimated_tempo, "__len__")
        else float(estimated_tempo)
    )
    return round(bpm_value, 1) if bpm_value > 0 else DEFAULT_BPM

def frames_to_quarter_length(frame_count, sample_rate, bpm=DEFAULT_BPM):
    # finds the actual duration so timing stays accurate if the sr changes
    seconds_per_frame = HOP_LENGTH / sample_rate
    duration_seconds = frame_count * seconds_per_frame
    raw_quarter_beats = duration_seconds * (bpm / 60.0)

    # rounds to avoid messy small fractions of a beat to make score cleaner
    quantized_beats = round(raw_quarter_beats * 2) / 2
    return max(0.5, quantized_beats)

def build_piano_score(detected_frequencies, is_note_active, sample_rate, audio_waveform=None):
    piano_score = music21.stream.Score()
    piano_part = music21.stream.Part()
    piano_part.append(music21.instrument.Piano())

    detected_bpm = detect_tempo_bpm(audio_waveform, sample_rate) if audio_waveform is not None else DEFAULT_BPM
    onset_frames = (
        get_onset_frame_set(audio_waveform, sample_rate) if audio_waveform is not None else set()
    )
    current_pitch_label = None
    consecutive_frame_count = 0

    for frame_index, (frequency_hz, note_playing) in enumerate(zip(detected_frequencies, is_note_active)):
        has_valid_pitch = bool(note_playing)
        # relys on pyin is_note_active to determine rests rather than guessing for NaN frequencies.
        pitch_label = librosa.hz_to_note(frequency_hz, unicode=False) if has_valid_pitch else "REST"

        is_new_attack_on_same_pitch = (
            consecutive_frame_count > 0 
            and pitch_label == current_pitch_label 
            and frame_index in onset_frames
        )
        if pitch_label == current_pitch_label and not is_new_attack_on_same_pitch:
            consecutive_frame_count += 1
        else:
            if current_pitch_label is not None and consecutive_frame_count >= MIN_CONSECUTIVE_FRAMES:
                note_duration = frames_to_quarter_length(consecutive_frame_count, sample_rate, bpm=detected_bpm)
                if current_pitch_label == "REST":
                    piano_part.append(music21.note.Rest(quarterLength=note_duration))
                else:
                    piano_part.append(music21.note.Note(current_pitch_label, quarterLength=note_duration))

            current_pitch_label = pitch_label
            consecutive_frame_count = 1

    if current_pitch_label is not None and consecutive_frame_count >= MIN_CONSECUTIVE_FRAMES:
        note_duration = frames_to_quarter_length(consecutive_frame_count, sample_rate, bpm=detected_bpm)
        if current_pitch_label == "REST":
            piano_part.append(music21.note.Rest(quarterLength=note_duration))
        else:
            piano_part.append(music21.note.Note(current_pitch_label, quarterLength=note_duration))

    piano_score.append(piano_part)

    piano_part.insert(0, music21.tempo.MetronomeMark(number=detected_bpm))
    if len(piano_part.notes) > 0:
        estimated_key = piano_score.analyze("key")
        piano_part.insert(0, estimated_key)

    return piano_score, piano_part

def export_sheet_music(piano_score, input_audio_path, output_directory="outputs"):
    """Export the piano score as a MusicXML file"""
    os.makedirs(output_directory, exist_ok=True)
    # strips the file extension and adds .musicxml for a cleaner looking output also prevents nested directories
    base_filename = os.path.splitext(os.path.basename(input_audio_path))[0]
    output_file_path = os.path.join(output_directory, f"{base_filename}.musicxml")

    piano_score.write("musicxml", fp=output_file_path)
    return output_file_path

def get_onset_frame_set(audio_waveform, sample_rate):
    """Returns where new note attacks occur, this helps with repeating pitches."""
    onset_frames = librosa.onset.onset_detect(
        y=audio_waveform,
        sr=sample_rate,
        hop_length=HOP_LENGTH,
        backtrack=False,
    )
    return set(int(frame) for frame in onset_frames)

def log_transcription_history(input_audio_path, detected_note_count, output_file_path, log_path="history.csv"):
    """Append a summary record of the completed transcription to a local CSV file."""
    file_already_exists = os.path.isfile(log_path)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(log_path, mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_already_exists:
            writer.writerow(["timestamp", "input_audio", "detected_notes", "output_sheet_music"])
        writer.writerow([timestamp, input_audio_path, detected_note_count, output_file_path])

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_piano_audio>")
        sys.exit(1)

    input_audio_path = sys.argv[1]
    print(f"Processing '{input_audio_path}'...")

    audio_waveform, sample_rate = load_piano_audio(input_audio_path)
    detected_frequencies, is_note_active = extract_piano_pitches(audio_waveform, sample_rate)
    piano_score, piano_part = build_piano_score(
        detected_frequencies, is_note_active, sample_rate, audio_waveform
    )

    detected_note_count = len(piano_part.notes)
    if detected_note_count == 0:
        print("Warning: No clear piano notes were detected in this recording.")
        sys.exit(0)

    output_file_path = export_sheet_music(piano_score, input_audio_path)
    log_transcription_history(input_audio_path, detected_note_count, output_file_path)

    print(f"Success! Transcribed {detected_note_count} notes -> '{output_file_path}'")
    print("Run summary logged to 'history.csv'.")


if __name__ == "__main__":
    main()