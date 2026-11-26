# Ideas → my space

Masih's (TheMasihZn) one personal operating system across every device, built
on one rule: **information is the only thing that matters, and nothing is ever
lost.**

| Read | What it is |
|---|---|
| [`plan/masterPlan.md`](plan/masterPlan.md) | The whole plan, categorized: laws, graph, recording, audio, gaze, pipelines, power, what exists vs. what must be invented |
| [`plan/seeds.md`](plan/seeds.md) | The inventions list, with dates — the priority record |
| [`plan/rawInputs.md`](plan/rawInputs.md) | My own words, unedited, to give to any other LLM |
| [`DECISIONS.md`](DECISIONS.md) | What was decided and built while I was away, and what's next |
| `plan/timestamps/` | Independent RFC 3161 timestamps of the plan, added automatically |

## What runs today

### Set up once (Termux on the phone)

```
pkg install python ffmpeg git gh android-tools termux-api
pip install numpy matplotlib
termux-setup-storage
gh auth login
gh repo clone TheMasihZn/Ideas
# or: git clone https://github.com/TheMasihZn/Ideas
cd Ideas
git checkout mySpace
```

Optional, for speech subtitles: `pip install faster-whisper`

### `mySpace/audioPipeline` — every sound, kept visible

```
python mySpace/audioPipeline/audioPipeline.py "myRecording.mp4" --speaker masih
```

Writes `myRecording.mp4.audioPackage/` next to the file: loudness track,
spectrogram (image + numbers), `subtitles.srt` with speech and sound cues
(`[silence]`, `[loud]`), and a manifest with the original's hash. The original is
never touched.

### `mySpace/seekbarPlayer` — the loudness graph on the seek bar

Open `mySpace/seekbarPlayer/index.html` in the phone's browser → pick a video →
the loudness graph is drawn on the seek bar (touch/drag to seek), the spectrogram
plays underneath, and you can load an `.srt`. Runs fully on the device.

### `mySpace/recordFormat` — state, not pixels

```
adb pair <ip>:<port>      # Settings → Developer options → Wireless debugging
adb connect <ip>:<port>
python mySpace/recordFormat/record.py capture today.record
python mySpace/recordFormat/record.py html today.record
```

Records the screen's UI tree as entropy frames (Φ_n = Φ_(n−1) + ∂Φ_n — a frame
only when something changes), then `today.record/replay.html` replays it as HTML.
Try the included example: open
`mySpace/recordFormat/examples/chat.record/replay.html`.

### `mySpace/pipelineRunner` — declare now, run later

```
python mySpace/pipelineRunner/pipelineRunner.py run mySpace/pipelineRunner/examples/*.json --every 300
```

Examples: screen recordings minus the last 10 s → YouTube outbox when online;
new photos → backup folder when online; recordings → audio packages while
charging.

### `mySpace/gazeCalibration` — the calibration map for Gaze Screen

A Python module: feed it (eye positions, head pose, screen point) pairs from
MediaPipe, it maps gaze to screen pixels, falls back to one eye, and keeps
refining from taps. Used next in `TheMasihZn/GazeScreen`.

### `mySpace/procRandom` — random numbers from /proc

TypeScript app: reads the kernel's virtual files (`/proc/diskstats`, `/proc/stat`, `/sys` battery and temperatures…) frame by frame and turns their differences into random numbers. See [`mySpace/procRandom/README.md`](mySpace/procRandom/README.md).

```
pkg install nodejs
cd mySpace/procRandom && npm install && npm run build
node dist/src/cli.js --watch
```

### Tests

```
python -m unittest discover -s mySpace/tests -p "test_*.py"
node mySpace/tests/seekbarCore.test.js
```

They also run on GitHub Actions on every push.

---

## Earlier ideas (kept)

Spacetime -> Hausdorff Dimention with plank length rank

An adjustable hair trimmer combe to create smooth increase (e.g from 0mm to 10mm) in the hair length
