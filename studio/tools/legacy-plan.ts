import {readFile} from 'node:fs/promises';
import {adaptLegacyStory} from '../src/legacy.ts';

try {
  const path = process.argv[2];
  if (!path) throw new Error('Uso: npm run plan -- caminho/story.json');
  const plan = adaptLegacyStory(JSON.parse(await readFile(path, 'utf8')));
  process.stdout.write(JSON.stringify(plan, null, 2) + '\n');
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
