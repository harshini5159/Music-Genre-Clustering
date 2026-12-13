
import json
from pathlib import Path

import librosa
import numpy as np
import pandas as pd

# Paths are based on this script's location.
BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "catalog.json"
AUDIO_DIR = BASE_DIR / "audio"
OUTPUT_PATH = BASE_DIR / "audio_features.csv"


def analyze_song(audio_path):
    """Extract audio features from one song."""
    y, sr = librosa.load(str(audio_path), sr=22050, mono=True)

    if len(y) == 0:
        raise ValueError("Audio file contains no readable audio.")

    features = {
        "duration_seconds": float(librosa.get_duration(y=y, sr=sr)),
        "tempo_bpm": float(librosa.feature.tempo(y=y, sr=sr)[0]),
        "rms_energy": float(np.mean(librosa.feature.rms(y=y))),
        "spectral_centroid": float(
            np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
        ),
        "spectral_rolloff": float(
            np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))
        ),
        "zero_crossing_rate": float(
            np.mean(librosa.feature.zero_crossing_rate(y=y))
        ),
    }

    # Average 13 MFCC coefficients across the song.
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    for i in range(13):
        features[f"mfcc_{i + 1}"] = float(np.mean(mfcc[i]))

    # Average 12 chroma features across the song.
    chroma = librosa.feature.chroma_stft(y=y, sr=sr)
    for i in range(12):
        features[f"chroma_{i + 1}"] = float(np.mean(chroma[i]))

    return features


def main():
    if not CATALOG_PATH.exists():
        print(f"ERROR: Catalog not found: {CATALOG_PATH}")
        return

    if not AUDIO_DIR.exists():
        print(f"ERROR: Audio folder not found: {AUDIO_DIR}")
        return

    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        catalog = json.load(file)

    # Support either a catalog object with a songs list or a list of songs.
    songs = catalog.get("songs", []) if isinstance(catalog, dict) else catalog

    if not isinstance(songs, list):
        print("ERROR: Expected a list of songs in catalog.json.")
        return

    results = []
    analyzed_files = set()

    for song in songs:
        if not isinstance(song, dict):
            continue

        # Try common audio filename fields from the catalog.
        filename = next(
            (
                song[key]
                for key in ("filename", "audio_file", "audio", "file", "path")
                if isinstance(song.get(key), str) and song[key].strip()
            ),
            None,
        )

        if not filename:
            print(f"WARNING: No audio filename found for song: {song}")
            continue

        # Use only the filename, preventing paths from escaping audio/.
        audio_path = AUDIO_DIR / Path(filename).name

        if not audio_path.is_file():
            print(f"WARNING: Audio file not found: {audio_path.name}")
            continue

        if audio_path.name in analyzed_files:
            continue
        analyzed_files.add(audio_path.name)

        try:
            print(f"Analyzing: {audio_path.name}")
            features = analyze_song(audio_path)
            features["filename"] = audio_path.name

            # Preserve useful catalog metadata when available.
            for key in ("title", "artist", "language", "genre"):
                if key in song:
                    features[key] = song[key]

            results.append(features)
        except Exception as error:
            print(f"WARNING: Could not analyze {audio_path.name}: {error}")

    if not results:
        print("No songs were analyzed. Check the catalog filename fields.")
        return

    dataframe = pd.DataFrame(results)
    dataframe.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

    print(f"\nSUCCESS: Analyzed {len(results)} song(s).")
    print(f"Features saved to: {OUTPUT_PATH}")
    print(f"CSV rows: {len(dataframe)}")
    print(f"Feature columns: {len(dataframe.columns)}")


if __name__ == "__main__":
    main()
