---
id: seeds
title: Seeds — inventions and priority record
author: Masih (TheMasihZn)
firstExpressed: 2026-11-23, voice chat with Claude, about 15:28 Europe/Rome (UTC+1)
writtenToRepo: 2026-11-26
evidence: [rawInputs.md, git commit history of this repository]
---

# Seeds — what I am claiming I thought of, and when

These are the ideas in my space that are new or new combinations, as of the date
above. Each line says what it is. The wording I actually used is in
[`rawInputs.md`](rawInputs.md).

## How this file works as a record

- **The date I said it:** 23 November 2026, voice conversation with Claude
  (Europe/Rome). That conversation and the doc made from it
  (https://claude.ai/artifact/DqwCrY9Ne5k7jsNR8Kt5dM) are the first record.
- **An independent timestamp:** the commit that added this file is dated by
  GitHub's servers, not by me. A commit's push time is logged by GitHub, so it is
  stronger than a date I type myself. A notary or a trusted timestamping service
  (RFC 3161) is stronger still — see `../DECISIONS.md`.
- **What this does not do (not legal advice, Claude is not a lawyer):** ideas
  themselves are generally not protected; specific implementations, code and
  patentable inventions are. A dated record helps show *when* I expressed
  something. In Italy and the EU, publishing an invention (a public repo, a
  YouTube stream) before filing a patent can destroy its novelty — there is no
  grace period. This is why this repository is **private** for now.

## The seeds

| # | Seed | What it is |
|---|------|-----------|
| 1 | Replay-by-subtraction voice loop | Store only the text ("masih said …"); regenerate the voice from my trained voice model; subtract it from the real recording to get everything that wasn't me; the gap is the continuous training signal. |
| 2 | One virtual-mic OS service | A single virtual microphone every app pulls from, which does transcription, speaker tagging, noise separation (both kept), decibel track and spectrogram once, at the source. |
| 3 | Sandbox capture/replay | Each app runs in its own virtualized sandbox; apps that block screen capture are recorded anyway because the sandbox tells them nothing is recording; the sandbox is the unit recorded and replayed. |
| 4 | `.record`, state not pixels | Recording = the app (f) + inputs and seed (x), stored as entropy frames `Φ_n = Φ_(n−1) + ∂Φ_n`, replayed on an identical virtualized OS; MP4 only when sharing. With the recreation ladder: UI as HTML → stream link + timestamp → file by hash → pixels only for that region and time. |
| 5 | The graph as OS substrate | My space is a graph: nodes are computers (down to an ESP32), edges are channels; the **law** (permanent full history) vs. the **active session** of each computer; one shared home screen across all edges. |
| 6 | Φrame Entropy | Frames of positions × events as the one measure of everything; forward entropy drives planning, surprise drives learning; time derived from entropy. |
| 7 | Energy from computation | Every task's energy is derived from its computation (down to flip-flop switches), one law for digital, quantum and biological substrates, each with its own local unit. |
| 8 | Visual pipeline language → Lua | Node-graph pipelines with deferred conditions ("when online", "when charging"), compiled to a Lua runner; declare the destination before the render even starts. |
| 9 | Transferable skills | Every capability (gaze, voice, personality) is grown once as a learned skill in one shared structure and its weights are pushed to every device. |
| 10 | No-loss captions | SRT carries accessibility metadata (speaker, tone, sounds, costs); audio is kept visually as decibel track + spectrogram so it is fully recoverable without hearing. |
| 11 | Gaze as a system channel | Always-on eye tracking on every device; per-device calibration over corners, distances and angles; tracked zone = wherever at least one eye is visible; continuous self-correction from taps. |

## What makes them stronger over time

Building them. Each folder under `mySpace/` that runs is a dated, working
implementation of a seed, which is worth far more as evidence than the idea alone:

| Seed | Implementation in this repo |
|------|-----------------------------|
| 4 | `mySpace/recordFormat` |
| 2, 10 | `mySpace/audioPipeline`, `mySpace/seekbarPlayer` |
| 8 | `mySpace/pipelineRunner` |
| 11 | `mySpace/gazeCalibration` |
