// news-image-20261128 — entrypoint (Node 22, standard library only).
//
// The entry is the front-page image beside this file: copy it, byte for
// byte, to the grader's output directory as entry.png, then sanity-check
// it against the gate's limits (whole PNG, at most 1 MiB, at most
// 1024x1024) and warn on stderr when a limit is past. The check never
// changes the bytes written, so two runs always produce identical output.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

const bytes = readFileSync(source);
mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);

for (const problem of gateProblems(bytes)) {
  console.error(`main.ts: ${problem}`);
}

// The gate's limits, checked from the file's own bytes: a PNG's signature
// and IHDR dimensions, plus the byte cap. Returns one line per problem,
// none when the picture is within every limit.
function gateProblems(buf: Buffer): string[] {
  const problems: string[] = [];
  if (buf.length > MAX_BYTES) {
    problems.push(
      `entry.png is ${buf.length.toLocaleString('en-US')} bytes (max ${MAX_BYTES.toLocaleString('en-US')})`,
    );
  }
  const magic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng =
    buf.length >= 24 &&
    magic.every((byte, i) => buf[i] === byte) &&
    buf.toString('latin1', 12, 16) === 'IHDR';
  if (!isPng) {
    problems.push('entry.png is not a PNG (bad signature or missing IHDR)');
    return problems;
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    problems.push(`entry.png is ${width}x${height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`);
  }
  if (width < 1 || height < 1) {
    problems.push(`entry.png is ${width}x${height} pixels (min 1x1)`);
  }
  // The gate wants a whole PNG: every chunk through the IEND trailer.
  // The last 12 bytes must be the IEND chunk (length 0, type IEND, CRC).
  const tail = buf.subarray(buf.length - 12);
  const isWhole =
    tail.length === 12 &&
    tail.readUInt32BE(0) === 0 &&
    tail.toString('latin1', 4, 8) === 'IEND';
  if (!isWhole) {
    problems.push('entry.png has no IEND trailer (truncated PNG)');
  }
  return problems;
}
