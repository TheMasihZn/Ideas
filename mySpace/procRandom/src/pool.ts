// An entropy pool: everything read is hashed in with SHA-256, and numbers come
// out of the hash, never straight from /proc. After every output the pool is
// re-hashed, so a number given out can't be used to work back to earlier ones.
import { createHash, randomBytes } from "node:crypto";
import { candidateSources, readAll } from "./sources.js";
import { difference, frameBytes, type Difference } from "./frame.js";
import type { Reading } from "./sources.js";

const sha256 = (...parts: (Buffer | string)[]) => {
  const hash = createHash("sha256");
  for (const part of parts) hash.update(part);
  return hash.digest();
};

export interface PoolOptions {
  sources?: string[];
  mixKernel?: boolean;   // also mix in the kernel's own generator (crypto.randomBytes)
  seedBits?: number;     // entropy credit required before the first output
}

export interface FrameReport {
  n: number;
  bits: number;
  credit: number;
  parts: Difference[];
  blocked: string[];
}

export class ProcPool {
  private state = Buffer.alloc(32);
  private previous: Reading[] = [];
  private counter = 0n;
  private frames = 0;
  credit = 0;
  readonly sources: string[];
  readonly mixKernel: boolean;
  readonly seedBits: number;

  constructor(options: PoolOptions = {}) {
    this.sources = options.sources ?? candidateSources();
    this.mixKernel = options.mixKernel ?? false;
    this.seedBits = options.seedBits ?? 256;
  }

  /** Take one frame Φ_n of the machine and hash its difference into the pool. */
  absorbFrame(): FrameReport {
    const { readings, blocked } = readAll(this.sources);
    const delta = difference(this.previous, readings);
    const bits = this.frames === 0 ? 0 : delta.bits;   // the first frame is a baseline, not news
    this.state = sha256("absorb", this.state, frameBytes(readings), process.hrtime.bigint().toString());
    if (this.mixKernel) this.state = sha256("kernel", this.state, randomBytes(32));
    this.previous = readings;
    this.credit += bits;
    this.frames += 1;
    return { n: this.frames - 1, bits, credit: this.credit, parts: delta.parts, blocked };
  }

  /** Keep taking frames until the pool holds enough credited entropy. */
  seed(onFrame?: (report: FrameReport) => void, maxFrames = 10_000): void {
    while (this.credit < this.seedBits && this.frames < maxFrames) {
      const report = this.absorbFrame();
      onFrame?.(report);
    }
    if (this.credit < this.seedBits && !this.mixKernel) {
      throw new Error(`only ${this.credit.toFixed(1)} bits of change found in ${this.frames} frames — ` +
        `this device hides most of /proc; try --mixKernel`);
    }
  }

  /** n random bytes. */
  bytes(count: number): Buffer {
    if (this.credit < this.seedBits && !this.mixKernel) this.seed();
    const out: Buffer[] = [];
    let have = 0;
    while (have < count) {
      this.absorbFrame();                                 // fresh frame for every block
      const block = sha256("output", this.state, this.counter.toString());
      this.counter += 1n;
      out.push(block);
      have += block.length;
    }
    this.state = sha256("forward", this.state);         // forget what led to this output
    return Buffer.concat(out).subarray(0, count);
  }

  /** Uniform integer in [min, max], with no modulo bias (rejection sampling). */
  integer(min: bigint, max: bigint): bigint {
    if (max < min) throw new Error("max must be ≥ min");
    const range = max - min + 1n;
    const width = Math.max(1, Math.ceil(range.toString(2).length / 8) + 1);
    const space = 1n << BigInt(width * 8);
    const limit = space - (space % range);
    for (;;) {
      const value = BigInt("0x" + this.bytes(width).toString("hex"));
      if (value < limit) return min + (value % range);
    }
  }

  /** Uniform float in [0, 1) with 53 random bits. */
  float(): number {
    const value = BigInt("0x" + this.bytes(7).toString("hex")) >> 3n;
    return Number(value) / 2 ** 53;
  }
}
