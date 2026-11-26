# procRandom

Random numbers from how the machine's **virtual files** change — `/proc/diskstats`
(how the drives are going), `/proc/stat`, `/proc/interrupts`, `/proc/vmstat`,
`/proc/meminfo`, `/proc/net/dev`, battery current and temperatures in `/sys`.
These files don't exist on any disk: the kernel writes them at the moment they're
read, so every read is a fresh look at the machine.

It works in Φrames: each read of all sources is a frame Φ_n, and only the
difference ∂(Φ_n) = Φ_n − Φ_(n−1) counts as new information. Every frame goes
into a SHA-256 pool, and numbers come out of the pool, never straight from `/proc`.

## Run it on the phone (Termux)

```
pkg install nodejs
cd Ideas/mySpace/procRandom
npm install
npm run build
```

```
node dist/src/cli.js --sources
node dist/src/cli.js 10 --min 1 --max 6
node dist/src/cli.js --watch
node dist/src/cli.js --check
```

| Command | What it does |
|---|---|
| `--sources` | which files this device lets us read, and which change |
| `N --min a --max b` | N integers, uniform, no modulo bias |
| `N --float` | N numbers in [0, 1) |
| `--bytes N` | N random bytes as hex |
| `--watch` | live: every frame, the bits its ∂ brought and from which file |
| `--check` | Shannon entropy, chi-square and bit balance on 100 000 bytes |
| `--mixKernel` | also mix in the kernel's own generator |
| `--json` | machine-readable output |

## Honest limits

- **Android blocks much of `/proc`** for apps (SELinux, since Android 8): on the
  Fold, `/proc/stat`, `/proc/diskstats` and `/proc/interrupts` will probably show
  as blocked in Termux. What stays readable (`/proc/self/*`, `/proc/meminfo`,
  `/proc/uptime`, battery and thermal files) is usually enough to seed; if not, it
  says so. With root (your custom ROM) everything is readable.
- **The bits per frame are an estimate**, deliberately conservative (≤ 4 bits per
  changed counter, ≤ 16 per file per frame), not a measurement. Counters are
  partly predictable.
- **For passwords, keys or anything secret, use `--mixKernel`.** The kernel's
  generator (`/dev/urandom`) already collects this kind of noise, with years of
  review behind it. This app is for seeing *where* the randomness of the machine
  comes from, and for using it.

## Tests

```
npm test
```
