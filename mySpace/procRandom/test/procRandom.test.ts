import { test } from "node:test";
import assert from "node:assert/strict";
import { difference } from "../src/frame.js";
import { ProcPool } from "../src/pool.js";
import { quality } from "../src/quality.js";
import { probe } from "../src/sources.js";

test("no change between frames credits no counter entropy", () => {
  const frame = [{ path: "/proc/x", text: "cpu 10 20 30", nanoseconds: 10n }];
  assert.equal(difference(frame, frame).bits, 0);
});

test("a counter that moves is credited, capped at 4 bits", () => {
  const before = [{ path: "/proc/x", text: "reads 1000", nanoseconds: 10n }];
  const after = [{ path: "/proc/x", text: "reads 1000000", nanoseconds: 10n }];
  const result = difference(before, after);
  assert.equal(result.parts[0].changedNumbers, 1);
  assert.equal(result.bits, 4);
});

test("this machine has readable, changing sources", () => {
  assert.ok(probe().some((source) => source.changes));
});

test("integers stay in range and cover it", () => {
  const pool = new ProcPool({ seedBits: 64 });
  const seen = new Set<bigint>();
  for (let i = 0; i < 600; i++) {
    const value = pool.integer(1n, 6n);
    assert.ok(value >= 1n && value <= 6n);
    seen.add(value);
  }
  assert.equal(seen.size, 6);
});

test("floats are in [0, 1)", () => {
  const pool = new ProcPool({ seedBits: 64 });
  for (let i = 0; i < 200; i++) {
    const value = pool.float();
    assert.ok(value >= 0 && value < 1);
  }
});

test("output bytes look uniform", () => {
  const pool = new ProcPool({ seedBits: 64 });
  const result = quality(pool.bytes(50_000));
  assert.ok(result.pass, JSON.stringify(result));
});
