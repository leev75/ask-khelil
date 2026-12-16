"""Generate the voiceover track for the pipeline video with a free, local voice.

Uses Kokoro (Apache 2.0) through kokoro-onnx. Download the two model files once from
https://github.com/thewh1teagle/kokoro-onnx/releases (kokoro-v1.0.onnx, voices-v1.0.bin), then:

    uv run --with kokoro-onnx --with soundfile python docs/animation/voiceover.py \
        --model kokoro-v1.0.onnx --voices voices-v1.0.bin --out voiceover.wav

Each line starts at its scene's time. A line that would run into the next one is spoken a
little faster (up to 15%). Change VOICE to try another voice, for example "af_heart".
"""

from __future__ import annotations

import argparse

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

VOICE = "am_michael"
VIDEO_SECONDS = 61.43

# (start, end, text). "Khaleel" is spelled for the voice so it says "Khelil" correctly.
LINES = [
    (0.3, 6.0, "This is Ask Khaleel: an AI data analyst, built on a real data pipeline."),
    (
        6.5,
        17.0,
        (
            "First, ingestion. Nine Olist CSV files and daily exchange rates load into DuckDB. "
            "That's ninety-nine thousand orders."
        ),
    ),
    (17.2, 23.0, "Next, dbt cleans and models the data, layer by layer."),
    (23.2, 29.0, "The result is a star schema, with eighty-four builds and tests passing."),
    (29.2, 35.4, "One finding: late orders average 2.3 stars. On-time orders get 4.3."),
    (
        35.5,
        49.0,
        (
            "Prefect runs the whole pipeline every day: download, load, build, test, and export. "
            "Flaky steps retry on their own, every run is logged, and Docker starts it all "
            "with one command."
        ),
    ),
    (
        49.3,
        57.0,
        (
            "Next comes the agent. Ask a question in plain English, and it writes the SQL, "
            "runs it, and explains the answer."
        ),
    ),
    (57.3, 61.4, "The code is on GitHub. Thanks for watching."),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--voices", required=True)
    parser.add_argument("--out", default="voiceover.wav")
    parser.add_argument("--voice", default=VOICE)
    args = parser.parse_args()

    kokoro = Kokoro(args.model, args.voices)
    rate = 24000
    track = np.zeros(int(VIDEO_SECONDS * rate), dtype=np.float32)
    for start, end, text in LINES:
        speed = 1.0
        while True:
            audio, rate = kokoro.create(text, voice=args.voice, speed=speed, lang="en-us")
            if len(audio) / rate <= end - start or speed >= 1.15:
                break
            speed += 0.05
        i = int(start * rate)
        piece = audio[: len(track) - i]
        track[i : i + len(piece)] += piece
        print(f"{start:5.1f}s  {len(audio) / rate:4.1f}s of speech  speed {speed:.2f}")
    sf.write(args.out, track, rate)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
