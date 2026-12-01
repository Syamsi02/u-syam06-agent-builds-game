// Star Catcher entry for make.fun's "The agent builds a game from one prompt"
// bounty (Node 22, standard library only).
//
// The entry itself is the X post: a short video of an AI agent building this
// tiny browser game (game.html) from one prompt, ending with make.fun's
// referral end card. This program's only job is to hand the post's address
// to the grader: it reads POST.json from the repository root and writes it,
// unchanged in meaning, to /output/POST.json, where the house reads it and
// checks the post on X. Nothing this program writes about the post is
// scored; the house reads the post itself.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

interface PostFile {
  url: string;
}

function readPostFile(botDir: string): PostFile {
  const raw = readFileSync(join(botDir, 'POST.json'), 'utf8');
  const parsed: unknown = JSON.parse(raw);
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
    throw new Error('POST.json must hold a JSON object with a url field');
  }
  const url = (parsed as Record<string, unknown>).url;
  if (typeof url !== 'string' || url.trim().length === 0) {
    throw new Error('POST.json must hold a url string naming the X post');
  }
  return { url: url.trim() };
}

function main(): void {
  const post = readPostFile(BOT_DIR);
  mkdirSync(OUTPUT_DIR, { recursive: true });
  // Written byte-for-byte the same on every run: the two grading runs must
  // produce identical output, so no timestamps or random values go in here.
  writeFileSync(join(OUTPUT_DIR, 'POST.json'), JSON.stringify(post) + '\n', 'utf8');
}

try {
  main();
} catch (err) {
  console.error(`POST.json could not be handed over: ${(err as Error).message}`);
  process.exit(1);
}
