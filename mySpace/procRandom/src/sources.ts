// The virtual files we read. They aren't real files on a disk: the kernel writes
// them at the moment you read them, so every read is a fresh look at the machine
// (disk traffic, interrupts, CPU time, memory, battery current, temperatures…).
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

export interface Reading {
  path: string;
  text: string;
  nanoseconds: bigint; // how long the read itself took: timing jitter is entropy too
}

const fixedSources = [
  "/proc/diskstats",          // how the drives are going: reads, writes, sectors, ms busy
  "/proc/stat",               // CPU ticks per core, context switches, interrupts
  "/proc/interrupts",         // interrupt counts per device and per CPU
  "/proc/softirqs",
  "/proc/meminfo",
  "/proc/vmstat",             // page faults, paging in/out
  "/proc/loadavg",
  "/proc/uptime",
  "/proc/net/dev",            // bytes and packets per network interface
  "/proc/self/stat",
  "/proc/self/io",
  "/proc/self/schedstat",
  "/proc/sys/kernel/random/entropy_avail",
  "/proc/pressure/cpu",
  "/proc/pressure/io",
];

function globSys(folder: string, prefix: string, file: string): string[] {
  try {
    return readdirSync(folder)
      .filter((name) => name.startsWith(prefix))
      .map((name) => join(folder, name, file));
  } catch {
    return [];
  }
}

export function candidateSources(): string[] {
  return [
    ...fixedSources,
    ...globSys("/sys/class/power_supply", "", "current_now"),  // battery current, changes constantly
    ...globSys("/sys/class/power_supply", "", "voltage_now"),
    ...globSys("/sys/class/thermal", "thermal_zone", "temp"),
    ...globSys("/sys/block", "", "stat"),                       // per-drive stats
  ];
}

/** Read every source once. Sources the system doesn't allow (Android's SELinux
 *  blocks many /proc files for apps) are simply skipped and reported. */
export function readAll(paths: string[]): { readings: Reading[]; blocked: string[] } {
  const readings: Reading[] = [];
  const blocked: string[] = [];
  for (const path of paths) {
    const start = process.hrtime.bigint();
    try {
      const text = readFileSync(path, "utf8");
      readings.push({ path, text, nanoseconds: process.hrtime.bigint() - start });
    } catch {
      blocked.push(path);
    }
  }
  return { readings, blocked };
}

/** Which sources can this device read at all, and which actually change. */
export function probe(paths = candidateSources()): { path: string; readable: boolean; changes: boolean }[] {
  const first = readAll(paths);
  const busy = Date.now() + 50;
  while (Date.now() < busy) { /* let the machine move a little */ }
  const second = readAll(paths);
  const before = new Map(first.readings.map((r) => [r.path, r.text]));
  const after = new Map(second.readings.map((r) => [r.path, r.text]));
  return paths.map((path) => ({
    path,
    readable: after.has(path),
    changes: after.has(path) && before.get(path) !== after.get(path),
  }));
}
