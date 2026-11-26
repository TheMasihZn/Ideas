// Tests the pure functions inside seekbarPlayer/index.html.  Run: node mySpace/tests/seekbarCore.test.js
const fs = require("fs");
const path = require("path");
const assert = require("assert");

const html = fs.readFileSync(path.join(__dirname, "..", "seekbarPlayer", "index.html"), "utf8");
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];
const module_ = { exports: {} };
new Function("module", script)(module_);
const { loudnessDb, fftMagnitude, spectrogramColumns, parseSrt, activeCues, formatTime } = module_.exports;

// loudness: full-scale square wave = 0 dB, silence = floor
const rate = 1000;
const loud = new Float32Array(rate).fill(1);
const quiet = new Float32Array(rate);
assert.ok(Math.abs(loudnessDb(loud, rate)[0]) < 1e-6);
assert.strictEqual(loudnessDb(quiet, rate)[0], -90);
assert.strictEqual(loudnessDb(loud, rate, 0.05).length, 20);

// fft: a pure tone peaks at its bin
const n = 256, bin = 10;
const tone = Array.from({ length: n }, (_, i) => Math.sin(2 * Math.PI * bin * i / n));
const mag = fftMagnitude(tone);
assert.strictEqual(mag.indexOf(Math.max(...mag)), bin);

// spectrogram shape
const cols = spectrogramColumns(new Float32Array(8000).map((_, i) => Math.sin(i / 3)), 50, 256);
assert.strictEqual(cols.length, 50);
assert.strictEqual(cols[0].length, 129);

// srt
const cues = parseSrt("1\n00:00:01,000 --> 00:00:02,500\nmasih: hello\n\n2\n00:00:03,000 --> 00:00:05,000\n[silence]\n");
assert.strictEqual(cues.length, 2);
assert.strictEqual(cues[0].end, 2.5);
assert.deepStrictEqual(activeCues(cues, 1.2), ["masih: hello"]);
assert.deepStrictEqual(activeCues(cues, 2.8), []);
assert.strictEqual(formatTime(125), "2:05");

console.log("seekbarCore: all tests passed");
