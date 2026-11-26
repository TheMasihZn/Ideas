// Quick statistical checks. Passing them doesn't prove randomness, failing them proves its absence.
export function quality(data: Buffer) {
  const counts = new Array<number>(256).fill(0);
  let ones = 0;
  for (const byte of data) {
    counts[byte] += 1;
    let b = byte;
    while (b) { ones += b & 1; b >>= 1; }
  }
  const expected = data.length / 256;
  let chiSquare = 0;
  let shannonBitsPerByte = 0;
  for (const count of counts) {
    chiSquare += (count - expected) ** 2 / expected;
    if (count) {
      const p = count / data.length;
      shannonBitsPerByte -= p * Math.log2(p);
    }
  }
  const onesFraction = ones / (data.length * 8);
  // 255 degrees of freedom: 99.9 % of truly random data falls between ~190 and ~330
  const pass = chiSquare > 190 && chiSquare < 330 && Math.abs(onesFraction - 0.5) < 0.005;
  return { bytes: data.length, shannonBitsPerByte, chiSquare, onesFraction, pass };
}
