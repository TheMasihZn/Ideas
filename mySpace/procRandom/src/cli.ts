#!/usr/bin/env node
import { ProcPool, type FrameReport } from "./pool.js";
import { probe } from "./sources.js";
import { quality } from "./quality.js";

const help = `procRandom — random numbers from how the machine's virtual files change

  procRandom                      one random integer 1..100
  procRandom 10 --min 1 --max 6   ten dice throws
  procRandom 5 --float            five numbers in [0, 1)
  procRandom --bytes 32           32 random bytes as hex
  procRandom --watch              live: every frame, how many bits it brought, from where
  procRandom --sources            which /proc and /sys files this device lets us read
  procRandom --check              quality test on 100 000 bytes
  options: --mixKernel  also mix in the kernel's generator (use this for anything secret)
           --json       machine-readable output
           --interval <ms>  pause between frames in --watch (default 500)`;

function option(name: string): string | undefined {
  const index = process.argv.indexOf(`--${name}`);
  return index >= 0 ? process.argv[index + 1] : undefined;
}
const flag = (name: string) => process.argv.includes(`--${name}`);
const json = flag("json");
const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

async function main() {
  if (flag("help") || flag("h")) return console.log(help);

  if (flag("sources")) {
    const result = probe();
    if (json) return console.log(JSON.stringify(result, null, 2));
    for (const source of result) {
      const mark = !source.readable ? "✗ blocked " : source.changes ? "✓ changing" : "· static  ";
      console.log(`${mark}  ${source.path}`);
    }
    const live = result.filter((s) => s.changes).length;
    return console.log(`\n${live} of ${result.length} sources are readable and changing on this device.`);
  }

  const pool = new ProcPool({ mixKernel: flag("mixKernel") });

  if (flag("watch")) {
    const interval = Number(option("interval") ?? 500);
    pool.absorbFrame();
    for (let step = 1; ; step++) {
      await sleep(interval);
      const report: FrameReport = pool.absorbFrame();
      const top = [...report.parts].sort((a, b) => b.bits - a.bits).slice(0, 3)
        .filter((p) => p.bits > 0).map((p) => `${p.path.replace(/^\/(proc|sys\/class)\//, "")} ${p.bits.toFixed(1)}`);
      const value = pool.integer(0n, 999_999n);
      if (json) console.log(JSON.stringify({ step, frame: report.n, bits: report.bits, value: Number(value) }));
      else console.log(`Φ_${step}  ∂ = ${report.bits.toFixed(1).padStart(6)} bits   ${String(value).padStart(6)}   ${top.join(" · ")}`);
    }
  }

  process.stderr.write("taking frames of /proc until there is enough change… ");
  pool.seed();
  process.stderr.write(`${pool.credit.toFixed(0)} bits\n`);

  if (flag("check")) {
    const result = quality(pool.bytes(100_000));
    return console.log(json ? JSON.stringify(result, null, 2) :
      `Shannon entropy: ${result.shannonBitsPerByte.toFixed(4)} bits/byte (ideal 8)\n` +
      `chi-square (255 df): ${result.chiSquare.toFixed(1)}  (random data: about 200–310)\n` +
      `ones: ${(result.onesFraction * 100).toFixed(3)} %  (ideal 50 %)\n` +
      `verdict: ${result.pass ? "looks uniform" : "NOT uniform"}`);
  }

  const bytesWanted = option("bytes");
  if (bytesWanted) {
    const hex = pool.bytes(Number(bytesWanted)).toString("hex");
    return console.log(json ? JSON.stringify({ hex }) : hex);
  }

  const countArgument = process.argv[2] && !process.argv[2].startsWith("--") ? process.argv[2] : "1";
  const count = Number(countArgument);
  const values: (number | string)[] = [];
  for (let i = 0; i < count; i++) {
    if (flag("float")) values.push(pool.float());
    else values.push(pool.integer(BigInt(option("min") ?? 1), BigInt(option("max") ?? 100)).toString());
  }
  console.log(json ? JSON.stringify(values) : values.join("\n"));
}

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
