// Saturday 5 December 2026 in one image: copies the pre-rendered front page (entry.png, drawn by
// render/draw.py from the stories in render/stories.py) to the grader's output folder.
// Node 22, standard library only; runs offline. Locally: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const target = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');

copyFileSync(source, target);
const bytes = statSync(target).size;
// The gate takes at most 1 MiB; say so loudly on a local run if a re-render ever grows past it.
if (bytes > 1048576) console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate`);
console.log(`wrote ${target} (${bytes} bytes)`);
