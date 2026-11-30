# Piano Transcription
A Python script designed to take a solo piano audio file and output sheet music.

## The Problem

The problem I am trying to solve is missing sheet music for many piano songs. Though you could do this with any instrument, it is mostly piano songs that lack sheet music and it's very annoying when trying to learn something you heard and liked.

## How It Works

The program takes an audio file that should be a solo piano audio file, analyzes the frequencies of the audio, and based on the timing, creates sheet music.

## Tech Stack
Language - Python

Libraries - librosa, music21

Data Storage - local CSV file for storing music history and summary AND output file of sheet music

External Data - publicly available piano audio files for testing. (librosa).

## Setup

1. git clone https://github.com/Adler-Probst/Piano-Transcription
2. cd Piano-Transcription
3. create and activate a virtual environment
   - Mac/Linux: 
        
        python3 -m venv .venv
        source .venv/bin/activate
    - Windows:
        
        python -m venv .venv
        .venv\Scripts\activate
4. pip install -r requirements.txt

## Usage

cd Piano-Transcription

python main.py inputs/name_of_sound_file.wav

# Piano Transcription
A Python script designed to take a solo piano audio file and output sheet music.

## The Problem

The problem I am trying to solve is missing sheet music for many piano songs. Though you could do this with any instrument, it is mostly piano songs that lack sheet music and it's very annoying when trying to learn something you heard and liked.

## How It Works

The program takes an audio file that should be a solo piano audio file, analyzes the frequencies of the audio, and based on the timing, creates sheet music.

## Tech Stack
Language - Python

Libraries - librosa, music21

Data Storage - local CSV file for storing music history and summary AND output file of sheet music

External Data - publicly available piano audio files for testing. (librosa).

## Setup

1. git clone https://github.com/Adler-Probst/Piano-Transcription
2. cd Piano-Transcription
3. create and activate a virtual environment
   - Mac/Linux: 
        
        python3 -m venv .venv
        source .venv/bin/activate
    - Windows:
        
        python -m venv .venv
        .venv\Scripts\activate
4. pip install -r requirements.txt

## Usage

cd Piano-Transcription

python main.py inputs/name_of_sound_file.wav

## Roadmap

### Completed Milestones (MVP)
- [x] **Repository & Environment Setup** Initialize project structure
- [x] **Audio Loading and Validation** Validate command-line file arguments and load mono audio
- [x] **Pitch Detection** Extract fundamental frequencies (`C2`–`C7`)
- [x] **Score Construction** Group consecutive pitch frames into `music21` notes and rests 
- [x] **Repeated Note Handling** re-struck notes on the same pitch split cleanly instead of merging into sustained notes.
- [x] **MusicXML Sheet Music Export** Export transcribed scores to output file
- [x] **Transcription Run Logging** Record run timestamps, input paths, note counts, and output file paths in `history.csv`.

### Planned Enhancements & Future Improvements
- [x] **Automatic Tempo & Key Estimation:** Estimate track BPM and infer key signatures via `music21`
- [ ] **Finer Rhythmic Subdivision:** Support sixteenth-note  and triplets
- [ ] **Polyphonic Chord Transcription:** Extend pitch extraction beyond single-note melodies
- [ ] **Direct PDF / Audio Playback Export:** rendered PDF sheet music export alongside MusicXML.

## Author

Adler Probst - https://github.com/Adler-Probst
