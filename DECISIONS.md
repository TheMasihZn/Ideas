---
id: decisions
title: Decisions taken while Masih was away (2026-11-26)
note: every decision here is reversible; each says how to undo it
---

# Decisions taken while you were away

You said: put everything in its own repository, build whatever can run, and
decide until you're back. These are the calls made, and why.

## 1. The repository is `TheMasihZn/Ideas` (private), on branch `mySpace`

- **Why private:** the plan and `plan/seeds.md` are your invention list. In Italy
  and the EU, publishing an invention before filing a patent can destroy its
  novelty (no grace period). Your `os` repo is public, so pushing there would have
  published everything. A private repo keeps that choice yours.
- **Why this repo:** a new repository couldn't be created from here (GitHub CLI
  not signed in), and your rule is to reuse old repos as workspaces. `Ideas` was
  almost empty and its name fits. Your two old ideas are kept at the bottom of the
  README.
- **Why a branch:** nothing overwrites `main` without you seeing it. Open the repo
  on GitHub → "Compare & pull request" → merge, or keep it as a branch.
- **To undo / change:** rename the repo to `mySpace` in Settings, or make it
  public when you decide to publish (after talking to a patent attorney, if you
  want patents).

## 2. Independent timestamps happen automatically

- Every push that changes `plan/*.md` runs the `timestamp` workflow: it hashes the
  plan files and gets an RFC 3161 timestamp from freetsa.org, saved under
  `plan/timestamps/`. That is a third party saying "these exact bytes existed at
  this time" — stronger than a date anyone types.
- Couldn't be done from here (the workspace can't reach freetsa.org); GitHub's
  runner can.

## 3. Runnable now = Python + HTML, phone-first

- Everything runs in **Termux** on the Fold (`pkg install python ffmpeg`) or in a
  phone browser. No PC needed.
- Pipelines are saved as a **JSON node graph** — the same data a visual node
  editor saves. That JSON is the source of truth; compiling it to the Lua runner
  in the KOReader shell is the next step, not a rewrite.

## 4. What was built, and what was not (yet)

| Built and tested | Seed |
|---|---|
| `mySpace/recordFormat` — `.record` as entropy frames Φ_n = Φ_(n−1) + ∂Φ_n, Android UI-tree capture over adb, HTML replay | 4 |
| `mySpace/audioPipeline` — any file → loudness track, spectrogram, SRT with sound cues (+ speech if faster-whisper is installed) | 2, 10 |
| `mySpace/seekbarPlayer` — loudness graph on a touchable seek bar, spectrogram, subtitles, all in the browser | 2, 10 |
| `mySpace/pipelineRunner` — deferred pipelines (whenOnline / whenCharging / whenIdle), queue survives restarts | 8 |
| `mySpace/gazeCalibration` — calibration map with interpolation, one-eye fallback, refine from taps | 11 |

Not built, because they need your phone, root, or accounts:

- **Sandbox virtualization / FLAG_SECURE capture** — needs a VirtualApp-style
  host or LSPosed on a rooted device.
- **Font-exact capture** (`Canvas.drawText` hook) — needs root + LSPosed.
- **Virtual microphone service** — needs root (or the custom ROM).
- **Voice clone + replay by subtraction** — needs your recordings and a GPU
  (Colab), plus XTTS / Demucs / pyannote.
- **YouTube upload** — needs your Google sign-in (OAuth). The pipeline already
  writes `*.outbox.json` job cards with the declared settings for it.

## 5. Format of the plan

Markdown, with a small YAML block on every section (id, tags, links): a person
reads it top to bottom, an LLM or a script can parse it. Your words are kept
unedited in `plan/rawInputs.md` so any other or future model can start from the
same source.
