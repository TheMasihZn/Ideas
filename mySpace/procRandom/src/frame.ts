// Φrame view of the machine: each read of all sources is a frame Φ_n.
// Only the difference ∂(Φ_n) = Φ_n − Φ_(n−1) carries new information, so only
// the difference is credited as entropy.
import type { Reading } from "./sources.js";

export interface Difference {
  path: string;
  changedNumbers: number;
  bits: number;          // conservative entropy estimate for this source in this frame
}

const numberPattern = /-?\d+/g;

function numbers(text: string): bigint[] {
  return (text.match(numberPattern) ?? []).map((value) => BigInt(value));
}

function log2(value: bigint): number {
  return value <= 0n ? 0 : value.toString(2).length - 1;
}

/**
 * Conservative estimate: a counter that moved by Δ is credited with at most
 * half of log2(|Δ|+1) bits, capped at 4 bits, because counters are partly
 * predictable (they mostly go up at a steady rate). Each read's timing is
 * credited at most 1 bit, and one source at most 16 bits per frame (many fields in
 * one file move together, e.g. meminfo). Under-crediting is safe; over-crediting isn't.
 */
export function difference(previous: Reading[], current: Reading[]): { parts: Difference[]; bits: number } {
  const before = new Map(previous.map((reading) => [reading.path, numbers(reading.text)]));
  const parts: Difference[] = [];
  let total = 0;
  for (const reading of current) {
    const old = before.get(reading.path);
    const now = numbers(reading.text);
    let changed = 0;
    let bits = reading.nanoseconds > 1000n ? 1 : 0;
    if (old) {
      for (let i = 0; i < Math.min(old.length, now.length); i++) {
        if (old[i] !== now[i]) {
          const delta = now[i] > old[i] ? now[i] - old[i] : old[i] - now[i];
          changed += 1;
          bits += Math.min(4, log2(delta + 1n) / 2);
        }
      }
    }
    bits = Math.min(16, bits);
    parts.push({ path: reading.path, changedNumbers: changed, bits });
    total += bits;
  }
  return { parts, bits: total };
}

/** Bytes that represent the frame for the pool: the full text plus the timings. */
export function frameBytes(readings: Reading[]): Buffer {
  const pieces = readings.map((reading) => `${reading.path}\u0000${reading.nanoseconds}\u0000${reading.text}`);
  return Buffer.from(pieces.join("\u0001"), "utf8");
}
