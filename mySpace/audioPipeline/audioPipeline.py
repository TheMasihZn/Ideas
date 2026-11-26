#!/usr/bin/env python3
"""audioPipeline — no-loss audio layer for my space.

Takes any audio or video file and writes, next to it, a package folder
(`<name>.audioPackage/`) that keeps every channel of the sound in a form that can
be seen, searched and replayed:

    manifest.json      what the package holds + sha256 of the original (the
                       original itself is never changed or copied)
    loudness.json      decibel track, one value per window (the seek-bar graph)
    spectrogram.png    frequency x time x amplitude (the sound, made visible)
    spectrogram.json   the same spectrogram as numbers (lossy only in rounding)
    subtitles.srt      speech as timed text, when a transcriber is available,
                       plus sound cues ("[loud]", "[silence]") so nothing heard
                       is lost for someone who can't hear

Runs on a phone in Termux:
    pkg install python ffmpeg
    pip install numpy matplotlib           # matplotlib only for the PNG
    pip install faster-whisper             # optional, for speech-to-text
    python audioPipeline.py myRecording.mp4
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

SAMPLE_RATE = 16000


# ---------------------------------------------------------------- decoding
def decodeToMono(path: Path, sampleRate: int = SAMPLE_RATE) -> np.ndarray:
    """Decode any media file to mono float32 samples in [-1, 1] using ffmpeg."""
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found. In Termux: pkg install ffmpeg")
    command = [
        "ffmpeg", "-v", "error", "-i", str(path),
        "-vn", "-ac", "1", "-ar", str(sampleRate), "-f", "f32le", "-",
    ]
    raw = subprocess.run(command, check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------- loudness
def loudnessTrack(samples: np.ndarray, sampleRate: int, windowSeconds: float = 0.05,
                  floorDb: float = -90.0) -> list[float]:
    """RMS loudness in dBFS for consecutive windows (the seek-bar graph)."""
    window = max(1, int(round(sampleRate * windowSeconds)))
    count = int(np.ceil(len(samples) / window)) if len(samples) else 0
    padded = np.zeros(count * window, dtype=np.float64)
    padded[: len(samples)] = samples
    frames = padded.reshape(count, window) if count else padded.reshape(0, window)
    rms = np.sqrt(np.mean(frames ** 2, axis=1)) if count else np.array([])
    with np.errstate(divide="ignore"):
        decibels = 20.0 * np.log10(rms)
    decibels = np.maximum(decibels, floorDb)
    return [round(float(value), 2) for value in decibels]


# ---------------------------------------------------------------- spectrogram
def spectrogram(samples: np.ndarray, sampleRate: int, windowSize: int = 512,
                hop: int = 256) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Magnitude spectrogram in dB. Returns (dB[frequency, time], frequencies, times)."""
    if len(samples) < windowSize:
        samples = np.pad(samples, (0, windowSize - len(samples)))
    taper = np.hanning(windowSize)
    count = 1 + (len(samples) - windowSize) // hop
    index = np.arange(windowSize)[None, :] + hop * np.arange(count)[:, None]
    frames = samples[index] * taper
    magnitude = np.abs(np.fft.rfft(frames, axis=1)).T
    with np.errstate(divide="ignore"):
        decibels = 20.0 * np.log10(magnitude + 1e-10)
    frequencies = np.fft.rfftfreq(windowSize, 1.0 / sampleRate)
    times = (np.arange(count) * hop + windowSize / 2) / sampleRate
    return decibels, frequencies, times


def saveSpectrogramPng(decibels: np.ndarray, duration: float, sampleRate: int,
                       target: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    width = min(40.0, max(6.0, duration / 4.0))
    figure, axes = plt.subplots(figsize=(width, 3), dpi=100)
    top = decibels.max() if decibels.size else 0.0
    axes.imshow(decibels, origin="lower", aspect="auto", cmap="magma",
                vmin=top - 80, vmax=top, extent=[0, duration, 0, sampleRate / 2])
    axes.set_axis_off()
    figure.subplots_adjust(0, 0, 1, 1)
    figure.savefig(target)
    plt.close(figure)
    return True


# ---------------------------------------------------------------- subtitles
def formatSrtTime(seconds: float) -> str:
    milliseconds = int(round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def soundCues(loudness: list[float], windowSeconds: float, silenceDb: float = -50.0,
              loudDb: float = -10.0, minimumSeconds: float = 1.0) -> list[dict]:
    """Non-speech cues from the decibel track, so deaf viewers lose nothing."""
    cues: list[dict] = []

    def collect(test, label):
        start = None
        for index, value in enumerate(loudness + [None]):
            inside = value is not None and test(value)
            if inside and start is None:
                start = index
            elif not inside and start is not None:
                if (index - start) * windowSeconds >= minimumSeconds:
                    cues.append({"start": start * windowSeconds,
                                 "end": index * windowSeconds, "text": label})
                start = None

    collect(lambda value: value <= silenceDb, "[silence]")
    collect(lambda value: value >= loudDb, "[loud]")
    return cues


def transcribe(path: Path, speaker: str | None) -> list[dict]:
    """Speech to timed text with faster-whisper, if installed; else nothing."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return []
    model = WhisperModel("small", device="auto", compute_type="int8")
    segments, _ = model.transcribe(str(path), vad_filter=True)
    prefix = f"{speaker}: " if speaker else ""
    return [{"start": segment.start, "end": segment.end,
             "text": prefix + segment.text.strip()} for segment in segments]


def writeSrt(entries: list[dict], target: Path) -> None:
    ordered = sorted(entries, key=lambda entry: (entry["start"], entry["end"]))
    lines = []
    for number, entry in enumerate(ordered, start=1):
        lines += [str(number),
                  f"{formatSrtTime(entry['start'])} --> {formatSrtTime(entry['end'])}",
                  entry["text"], ""]
    target.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- package
def buildPackage(source: Path, output: Path | None = None, speaker: str | None = None,
                 windowSeconds: float = 0.05, transcribeSpeech: bool = True) -> Path:
    source = source.resolve()
    output = output or source.with_name(source.name + ".audioPackage")
    output.mkdir(parents=True, exist_ok=True)

    samples = decodeToMono(source)
    duration = len(samples) / SAMPLE_RATE

    loudness = loudnessTrack(samples, SAMPLE_RATE, windowSeconds)
    (output / "loudness.json").write_text(json.dumps(
        {"windowSeconds": windowSeconds, "unit": "dBFS", "values": loudness}))

    decibels, frequencies, times = spectrogram(samples, SAMPLE_RATE)
    (output / "spectrogram.json").write_text(json.dumps({
        "unit": "dB", "frequenciesHz": [round(float(f), 1) for f in frequencies],
        "timesSeconds": [round(float(t), 4) for t in times],
        "values": np.round(decibels, 1).tolist()}))
    hasPng = saveSpectrogramPng(decibels, duration, SAMPLE_RATE, output / "spectrogram.png")

    speech = transcribe(source, speaker) if transcribeSpeech else []
    cues = soundCues(loudness, windowSeconds)
    writeSrt(speech + cues, output / "subtitles.srt")

    manifest = {
        "kind": "audioPackage",
        "original": {"name": source.name, "sha256": sha256(source),
                     "note": "the original file is untouched; this package only adds information"},
        "durationSeconds": round(duration, 3),
        "sampleRate": SAMPLE_RATE,
        "files": {"loudness": "loudness.json", "spectrogramNumbers": "spectrogram.json",
                  "spectrogramImage": "spectrogram.png" if hasPng else None,
                  "subtitles": "subtitles.srt"},
        "speechTranscribed": bool(speech),
        "soundCues": len(cues),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="+", type=Path, help="audio or video files")
    parser.add_argument("--speaker", help='label for speech lines, e.g. "masih"')
    parser.add_argument("--noSpeech", action="store_true", help="skip speech-to-text")
    arguments = parser.parse_args()
    for path in arguments.files:
        package = buildPackage(path, speaker=arguments.speaker,
                               transcribeSpeech=not arguments.noSpeech)
        print(f"{path.name} -> {package}")


if __name__ == "__main__":
    main()
