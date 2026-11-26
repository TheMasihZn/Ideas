---
id: masterPlan
title: My Space — Master Plan
author: Masih (TheMasihZn)
firstExpressed: 2026-11-23 (voice chat with Claude, Europe/Rome)
writtenToRepo: 2026-11-26
source: https://claude.ai/artifact/DqwCrY9Ne5k7jsNR8Kt5dM
format: lossless markdown — every section carries an id, tags and links so a person reads it top to bottom and an LLM/script can parse it
links: [seeds.md, rawInputs.md, ../DECISIONS.md]
---

# My Space — Master Plan

One personal operating system ("my space") spanning every device, built on one
principle: **information is the only thing that matters, and nothing is ever lost.**
This file gathers everything, ties it together, and separates what already exists
(glue, don't rebuild) from what is genuinely new and must be invented.

Where something in this repo already runs, the section points to it with **▶ runs:**.

---

```yaml
id: laws
tags: [principle, invariant]
```
## 1. The core principles (the "laws")

These are the invariants everything else is a special case of.

- **Information, no loss.** Minimizing information loss is the stated goal. Every
  channel of information is encoded somehow, so nothing is lost because one device,
  sense or format can't receive it. *(This rule still needs a name.)*
- **State, not pixels.** What transfers between devices is information / state /
  session, never pixels. A recording saves the app plus its inputs and seed — the f
  and the x — so f(x) replays to the same result. An MP4 is made only when sharing
  outward.
- **Declare now, execute later.** Nothing waits on the user. Every process is
  deferrable to the right moment (power, internet, idle compute). An action splits
  into the decision (instant, the user's) and the execution (the machine's, when
  conditions allow).
- **Don't reinvent the wheel.** Prefer open source; isolate and glue only the needed
  parts. Standing job for Claude: say when a part already exists, and when a more
  general / more compressible solution supersedes a current one.
- **One general solution.** Any solution is the current best answer to a general
  problem; a denser, more efficient one replaces it *everywhere* that problem
  appears. Physics is the densest already-discovered compression.
- **Everything is an interface.** User, AI, keyboard, touch, storage, a process, a
  quantum or biological substrate — all are interfaces / nodes that can be
  delegated and swapped.
- **One physical bound.** Across all substrates, power is a function of
  computation. The computation-to-energy law is modelled once; the per-hardware unit
  (flip-flop, qubit, neuron) is only its local expression.

---

```yaml
id: graph
tags: [substrate, node, edge, law, session]
links: [laws]
```
## 2. The graph: nodes, edges, law vs. session

- At the most fundamental layer **my space is a graph**: nodes are computers
  (anything that computes — PC, phone, watch, ESP32), edges are the channels between
  them.
- **"Computer"** means any node in the computation graph; nodes differ in capacity,
  not in kind.
- **Two layers, kept distinct.** The **law** is the permanent full history — "the
  back computation of my existence" — the one version that keeps everything. The
  **active session** is one device's live running state, scaled to it, drawing from
  and feeding back into the law. A session can start, end, move between devices, or
  run on several at once.
- **Home screen = one shared surface.** The launcher is one surface across every
  edge; each device is a view onto the graph. From the phone, reach and replay the
  live snapshot of the PC running the same OS.
- **What moves along an edge is state.** Replaying the PC's session on the phone is
  the same operation live or after the fact, because state — not video — is recorded.

---

```yaml
id: recording
tags: [record, replay, sandbox, html, rrweb]
links: [laws, graph]
runs: [mySpace/recordFormat]
```
## 3. Recording & replay pipeline

- **One record button, everything captured.** No pre-recording settings (frame rate,
  mic, media-only); all choices move to replay, where the user hides what he doesn't
  want. Runnable now, before the OS exists — without going through a composite MP4.
- **Capture structure, not pixels.** Read the real UI tree (text, buttons, layout
  boxes, positions) → positioned HTML + CSS in a web view; store only what changed
  between frames. Modelled on **rrweb** (snapshot + diffs). Prototype goal: no
  visual difference between this playback and an MP4.
- **Entropy frames.** Every saved thing follows
  `Φ_n = Φ_(n−1) + ∂Φ_n` — entropy frame n is the previous entropy frame plus the
  difference of entropy (the seed of the next frame).
  **▶ runs:** `mySpace/recordFormat` — writes and replays a `.record` of UI-tree
  entropy frames as HTML.
- **The recreation ladder** (cheapest form that still rebuilds each thing):
  1. text/UI as HTML;
  2. streamable media as a link + timestamp (media session API);
  3. savable files stored once, by hash;
  4. screen-record only that region, only while playing, only when nothing above
     works (hardware-DRM video, raw game canvas).
- **The sandbox is the unit.** An execution layer virtualizes Android apps, each in
  its own sandbox: apps that block capture are recorded anyway (they are told the
  phone isn't recording); apps that refuse to coexist don't see each other. The
  sandbox is what is recorded AND replayed; the app never knows either happened.
  *Limit:* hardware DRM (Widevine L1) decodes in a secure path no OS layer can read
  → falls back to the link rung.
- **Font fidelity.** Carry SP (not DP) text size so HTML scales identically. With
  root (custom ROM): hook the draw path (Minikin/Skia, `Canvas.drawText` via
  LSPosed), record each string with exact font/size/colour/position, load the same
  `/system/fonts` files → pixel-for-pixel match.
- **SRT as a command track.** Timestamp + target element + action, driving a virtual
  keyboard attachable to any focusable element.
- **`.record` format.** A package simulated as a folder; lists every captured
  process and its effect on each I/O device; opening it replays in a sandboxed
  identical copy of the OS; exports to MP4/MKV or to outputs that don't exist yet
  (a vibration jacket). Timing is the shared axis. Ships on QEMU.
- **Size estimate (rough):** MP4 screen recording ≈ 2–4 GB/hour; structured
  recording ≈ tens of MB/hour (50–100× smaller), except stretches where real video
  or games are on screen.

---

```yaml
id: audio
tags: [audio, spectrogram, srt, voice, noLoss]
links: [laws, recording]
runs: [mySpace/audioPipeline, mySpace/seekbarPlayer]
```
## 4. Audio pipeline

- **Virtual microphone device** = the single source every app pulls from.
- **Speech-to-text on that feed**, tagging the speaker — `masih said "…"` — via his
  trained voice model.
- **Noise separated, both streams kept** (no-loss).
- **Replay by subtraction.** With a trained voice model, replay stores only the
  text; his voice is regenerated from it. Subtract the regenerated voice from the
  real recording → everything that wasn't him. That gap is also the continuous
  training signal that improves the model.
  *Honest flag:* the subtraction is only clean if timing, pitch and room acoustics
  line up almost perfectly; expect residual — treat the leftover as "real minus model
  error", still a training signal, not a perfect null.
- **Spectrogram at the virtual-file-system layer** that feeds every app's mic —
  made once at the source; audio + spectrogram + decibel track + transcript/SRT live
  together. The spectrogram is the visual shown while audio plays.
- **No-loss captions.** SRT carries not just words but accessibility metadata
  (speaker, tone, "door slams"); audio someone can't hear is kept visually (decibel
  track + full spectrogram).
- **Loudness graph on the seek bar**, touchable, to seek forward/back; every video
  gets subtitles, generated by speech recognition when missing.
- **▶ runs:** `mySpace/audioPipeline` (any audio/video → loudness track,
  spectrogram, SRT) and `mySpace/seekbarPlayer` (phone-browser player that draws the
  loudness graph over the seek bar, shows the spectrogram and subtitles).
- **Off-the-shelf parts:** Demucs (voice/noise split), pyannote (speaker ID), XTTS
  (voice cloning), whisper.cpp / faster-whisper (transcription), librosa/ffmpeg
  (spectrograms). **New parts:** replay-by-subtraction loop; running all of it as one
  virtual-mic OS service.

---

```yaml
id: gaze
tags: [camera, eyeTracking, calibration, gazeScreen]
links: [graph, laws]
runs: [mySpace/gazeCalibration]
repo: TheMasihZn/GazeScreen
```
## 5. Cameras & eye tracking (Gaze Screen)

- **Real-time feed of all cameras** across all his OSes — each camera a source node
  on the graph, viewable live from any device on one overview surface.
  *Flag:* raw multi-camera video resists state-not-pixels compression — decide per
  camera: always-on, on-demand, or motion-only.
- **Always-on eye tracking** on every device, system-wide. Gaze data (what, how
  long, which device) is a graph channel. Gaze Screen becomes a system service.
- **Install-time calibration per device:** look at corners/edges at several
  distances and angles; the model interpolates in-between poses from head pose +
  distance; seed at setup, then refine continuously (a tap where the gaze was = a
  free new calibration pair).
- **Eye-visibility boundary.** Tracked zone = wherever ≥ 1 eye is visible; lose both
  → stop; one-eye fallback at edges and head turns.
- **Accuracy levers:** 9–16 calibration points; IR beats a plain front camera; fuse
  head pose with iris; continuous per-user refinement.
- **Methodology:** the translation layer is a continuous, predictable "calibration
  map with interpolation", not a black box.
  **▶ runs:** `mySpace/gazeCalibration` — fits that map from calibration pairs and
  keeps refining it from confirmed taps.
- **Eye tracking is a separable, transferable skill**, trained once, weights pushed
  across my space. His definition: an AI is what an algorithm does, without anyone
  defining the specific algorithm.

---

```yaml
id: pipelines
tags: [pipeline, automation, deferred, nodeGraph]
links: [laws]
runs: [mySpace/pipelineRunner]
```
## 6. Pipelines & automation

- **Everything is pipelineable**, authored in a visual node-graph editor (Blender
  nodes / Node-RED / Unreal Blueprints style):
  `new recording → trim last 10s → upload to YouTube`;
  `new photo → when on Wi-Fi → back up to Google Cloud across all devices`.
- **Chosen approach:** don't lift Blender's GPL C++; take the *concept* (nodes, typed
  sockets, links, evaluation order), express it in his own declarative format,
  render the canvas with a web node library (LiteGraph.js, or Rete.js / Node-RED),
  compile the graph down to the Lua pipeline runner.
- **Every step waits for its condition** (online, charging, idle) instead of for him.
  **▶ runs:** `mySpace/pipelineRunner` — declarative pipelines with deferred
  conditions; the JSON graph is exactly what a node canvas would save.
- **Intent over the tools he already likes:** edit in CapCut, publish to
  Telegram/YouTube; destination and settings are declared before the expensive
  render starts, and the LLM carries the result the rest of the way.

---

```yaml
id: power
tags: [energy, computation, flipFlop]
links: [laws, graph]
```
## 7. Power as a first-class resource

- **Power from computation.** The OS knows each task's steps, compute time and nodes,
  so it derives the exact energy cost ("this save cost 0.0005 joules") instead of a
  vague battery %.
- **Flip-flop = the reducible digital unit**; energy per task reduces to flip-flop
  switches — a hardware-grounded floor.
- **Power-aware scheduling:** heavy AI work runs on nodes that have power; battery
  devices stay light (consume trained results, don't train).
- **Open branch:** quantum & biological computers get their own energy model (the
  flip-flop isn't their primitive) — all still obey the one computation-to-energy
  law. Quantum and biological interfaces are supported node types.

---

```yaml
id: existsVsNew
tags: [glue, invention, study]
links: [seeds.md]
```
## 8. What already exists vs. what must be invented

**Glue, don't rebuild (open source):** rrweb, Android Accessibility Service, Demucs,
pyannote, XTTS, whisper.cpp, librosa/ffmpeg, MediaPipe Iris, LiteGraph.js /
Node-RED, VirtualApp-style sandboxing, QEMU, Piper/Kokoro (on-device voices), CapCut.
Open-source agents as references for an embedded agent: OpenHands (MIT), Aider
(Apache-2.0), Goose (Apache-2.0), OpenCode (MIT); Anthropic's Claude Agent SDK.

**Genuinely new — the study / invention list** (full wording and priority record in
[`seeds.md`](seeds.md)):

1. Replay-by-subtraction voice loop.
2. One virtual-mic OS service unifying transcription, diarization, spectrogram,
   no-loss capture.
3. Per-app sandbox recording/replay that captures capture-blocking apps from the
   framework level.
4. State-not-pixels `.record` format replayed on an identical virtualized OS.
5. The node/edge graph as OS substrate, with law-vs-session layering.
6. Φrame Entropy as the universal measure under all of it.
7. Energy-from-computation accounting across digital / quantum / biological.
8. The visual pipeline language compiled to Lua.
9. Transferable-skill model: any capability (gaze, voice, personality) grown once,
   shared everywhere.

---

```yaml
id: iq
tags: [note]
```
## 9. Note on the "IQ" question

There's no IQ number that maps to "can build this"; giving one would be false
precision. What this needs is a nameable combination: systems thinking across
physics, ML, OS internals and signal processing; high tolerance for holding a large
architecture in mind; and years of sustained execution. All trainable.
