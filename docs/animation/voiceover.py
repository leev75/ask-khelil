"""Make the voiceover track for a video, with a free voice that runs on your computer.

Two engines, both free and open source:
    kokoro  a ready-made voice (Kokoro, Apache 2.0). Download kokoro-v1.0.onnx and
            voices-v1.0.bin once from https://github.com/thewh1teagle/kokoro-onnx/releases
    clone   your own voice, copied from a 20 to 30 second recording (Chatterbox, MIT).
            The model downloads itself from Hugging Face the first time.

Examples, from the repo root:

    uv run --with kokoro-onnx --with soundfile python docs/animation/voiceover.py \
        --video pipeline --engine kokoro --model kokoro-v1.0.onnx --voices voices-v1.0.bin

    uv run --python 3.11 --with chatterbox-tts --with soundfile python docs/animation/voiceover.py \
        --video overview --engine clone --sample my_voice.wav

Each line starts at its scene's time. A line that would run into the next one is sped up
a little (ffmpeg's atempo, which keeps the pitch). Then mix it into the video with the
ffmpeg command in README.md.
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

RATE = 24000

# (start, end, text) per video, in seconds. "Khaleel" is spelled for the voice so it says
# "Khelil" correctly. Starts match the scene times printed by the render (SECTIONS ...).
SCRIPTS = {
    "pipeline": {
        "length": 61.43,
        "lines": [
            (0.3, 6.0, "This is Ask Khaleel: an AI data analyst, built on a real data pipeline."),
            (
                6.5,
                17.0,
                (
                    "First, ingestion. Nine Olist CSV files and daily exchange rates load into "
                    "DuckDB. That's ninety-nine thousand orders."
                ),
            ),
            (17.2, 23.0, "Next, dbt cleans and models the data, layer by layer."),
            (23.2, 29.0, "The result is a star schema, with eighty-four builds and tests passing."),
            (29.2, 35.4, "One finding: late orders average 2.3 stars. On-time orders get 4.3."),
            (
                35.5,
                49.0,
                (
                    "Prefect runs the whole pipeline every day: download, load, build, test, and "
                    "export. Flaky steps retry on their own, every run is logged, and Docker starts "
                    "it all with one command."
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
        ],
    },
    "overview": {
        "length": 103.85,
        "lines": [
            (
                0.4,
                9.4,
                (
                    "A manager asks a simple question, then waits days for an analyst. "
                    "Ask Khaleel answers in seconds, and shows its work."
                ),
            ),
            (
                10.0,
                23.8,
                (
                    "The design has two halves. A data platform turns raw files and an API into "
                    "clean, tested tables. An AI agent reads those tables, read-only, to answer "
                    "your questions."
                ),
            ),
            (
                24.4,
                34.0,
                (
                    "The plan has eight phases, over about eight weeks. The first four are built: "
                    "setup, ingestion, modelling, and automation."
                ),
            ),
            (
                34.7,
                51.5,
                (
                    "Python loads nine CSV files and exchange rates into DuckDB. dbt turns them "
                    "into a tested star schema. Prefect and Docker run it every day. Already, the "
                    "data shows that late orders get much worse reviews."
                ),
            ),
            (
                52.2,
                66.7,
                (
                    "Next, the agent: a free LLM in a loop with tools. It searches the schema, "
                    "writes SQL, and runs it. Guardrails keep every query read-only and safe, and "
                    "a failed query gets fixed automatically."
                ),
            ),
            (
                67.4,
                76.5,
                (
                    "Then, evaluation. Eighty test questions with checked answers give one honest "
                    "number: execution accuracy."
                ),
            ),
            (
                77.2,
                86.9,
                (
                    "A Streamlit app puts it all in a chat, with charts and the SQL. Memory means "
                    "follow-ups just work: now split that by state."
                ),
            ),
            (
                87.6,
                97.4,
                (
                    "Finally, ship it: a live demo, tests on every push, and Docker. All with free "
                    "tools. Total cost: zero."
                ),
            ),
            (98.1, 103.8, "Ask Khaleel. Data engineering and AI engineering, in one project."),
        ],
    },
}


def kokoro_engine(model: str, voices: str, voice: str):
    from kokoro_onnx import Kokoro

    kokoro = Kokoro(model, voices)

    def speak(text: str) -> np.ndarray:
        audio, rate = kokoro.create(text, voice=voice, speed=1.0, lang="en-us")
        return resample(np.asarray(audio, dtype=np.float32), rate)

    return speak


def clone_engine(sample: str, exaggeration: float):
    from chatterbox.tts import ChatterboxTTS

    model = ChatterboxTTS.from_pretrained(device="cpu")

    def speak(text: str) -> np.ndarray:
        wav = model.generate(
            text, audio_prompt_path=sample, exaggeration=exaggeration, cfg_weight=0.5
        )
        return resample(wav.squeeze(0).numpy().astype(np.float32), model.sr)

    return speak


def resample(audio: np.ndarray, rate: int) -> np.ndarray:
    if rate == RATE:
        return audio
    x_old = np.linspace(0, 1, len(audio), endpoint=False)
    x_new = np.linspace(0, 1, int(len(audio) * RATE / rate), endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)


def trim_silence(audio: np.ndarray, threshold: float = 0.01) -> np.ndarray:
    loud = np.flatnonzero(np.abs(audio) > threshold)
    if len(loud) == 0:
        return audio
    pad = int(0.05 * RATE)
    return audio[max(loud[0] - pad, 0) : loud[-1] + pad]


def fit(audio: np.ndarray, seconds: float, max_speedup: float = 1.2) -> np.ndarray:
    """Speed a line up (pitch kept) when it is longer than its slot."""
    length = len(audio) / RATE
    if length <= seconds:
        return audio
    tempo = min(length / seconds, max_speedup)
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.wav", Path(tmp) / "out.wav"
        sf.write(src, audio, RATE)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"atempo={tempo:.3f}", dst],
            check=True,
        )
        out, _ = sf.read(dst, dtype="float32")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", choices=SCRIPTS, default="pipeline")
    parser.add_argument("--engine", choices=["kokoro", "clone"], default="kokoro")
    parser.add_argument("--model", help="kokoro: path to kokoro-v1.0.onnx")
    parser.add_argument("--voices", help="kokoro: path to voices-v1.0.bin")
    parser.add_argument("--voice", default="am_michael", help="kokoro: voice name")
    parser.add_argument("--sample", help="clone: your recording (wav, mp3 or m4a)")
    parser.add_argument(
        "--exaggeration", type=float, default=0.5, help="clone: 0.3 calm, 0.7 lively"
    )
    parser.add_argument("--out", default="voiceover.wav")
    args = parser.parse_args()

    if args.engine == "kokoro":
        speak = kokoro_engine(args.model, args.voices, args.voice)
    else:
        speak = clone_engine(args.sample, args.exaggeration)

    script = SCRIPTS[args.video]
    track = np.zeros(int(script["length"] * RATE), dtype=np.float32)
    for start, end, text in script["lines"]:
        audio = fit(trim_silence(speak(text)), end - start)
        i = int(start * RATE)
        piece = audio[: len(track) - i]
        track[i : i + len(piece)] += piece
        print(f"{start:6.1f}s  {len(audio) / RATE:4.1f}s of speech in a {end - start:4.1f}s slot")
    sf.write(args.out, track, RATE)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
