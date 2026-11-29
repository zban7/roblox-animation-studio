import {readFile} from 'node:fs/promises';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {z} from 'zod';
import {requestSchema} from './elevenlabs/contracts.ts';
import {estimate, prepareRequest, runJob, stageAudio} from './elevenlabs/jobs.ts';
import {createProvider, safeApi} from './elevenlabs/provider.ts';

const root = fileURLToPath(new URL('../../', import.meta.url));
const cache = resolve(process.env.ELEVENLABS_CACHE_DIR ?? resolve(root, '.cache/elevenlabs'));
const publicDirectory = resolve(root, 'studio/public');
const requestFile = requestSchema.extend({voicesFile: z.string().min(1).optional()});
const print = (value: unknown) => console.log(JSON.stringify(value, null, 2));
const client = () => createProvider(process.env.ELEVENLABS_API_KEY);

async function main() {
  const [command, arg, flag, credits] = process.argv.slice(2);
  switch (command) {
    case 'voices': {
      const shared = arg === 'library';
      if (!shared && arg !== 'workspace') throw new Error('Use voices workspace ou voices library');
      const page = shared && credits ? Number(credits) : 0;
      if (!Number.isSafeInteger(page) || page < 0) throw new Error('Informe uma página inteira a partir de zero');
      const api = client();
      const result = await safeApi(async () => {
        return shared
          ? api.voices.getShared({language: 'de', search: flag, page, pageSize: 20, includeCustomRates: false})
          : api.voices.search({search: flag, pageSize: 20, includeCustomRates: false, nextPageToken: credits});
      });
      print({
        voices: result.voices.map(voice => ({voiceId: voice.voiceId, name: voice.name, category: voice.category})),
        ...(shared ? {nextPage: result.hasMore ? page + 1 : undefined} : {nextPageToken: 'nextPageToken' in result ? result.nextPageToken : undefined}),
      });
      break;
    }
    case 'quota': {
      const api = client();
      const data = await safeApi(() => api.user.subscription.get());
      print({characterCount: data.characterCount, characterLimit: data.characterLimit,
        nextResetUnix: data.nextCharacterCountResetUnix});
      break;
    }
    case 'usage': {
      const days = Number(arg ?? 7);
      if (!Number.isSafeInteger(days) || days < 1 || days > 31) throw new Error('Informe de 1 a 31 dias');
      const day = 86400000;
      const tomorrow = (Math.floor(Date.now() / day) + 1) * day;
      const api = client();
      print(await safeApi(() => api.usage.get({
        startUnix: tomorrow - days * day, endUnix: tomorrow - 1000,
        metric: 'credits', aggregationInterval: 'day', breakdownType: 'none',
      })));
      break;
    }
    case 'estimate':
    case 'run': {
      if (!arg) throw new Error('Informe o caminho do JSON');
      const file = resolve(arg);
      const {voicesFile, ...input} = requestFile.parse(JSON.parse(await readFile(file, 'utf8')));
      if (voicesFile) {
        const saved = JSON.parse(await readFile(resolve(dirname(file), voicesFile), 'utf8'));
        const shared = requestSchema.shape.voices.parse(saved);
        input.voices = {...shared, ...input.voices};
      }
      const request = await prepareRequest(input, dirname(file));
      if (command === 'estimate') print(await estimate(cache, request));
      else {
        if (flag !== '--approve-credits' || !credits || !/^\d+$/.test(credits)) {
          throw new Error('Rode estimate primeiro e informe --approve-credits N');
        }
        print(await runJob(cache, request, Number(credits), client));
      }
      break;
    }
    case 'stage':
      print(await stageAudio(cache, arg, publicDirectory));
      break;
    default:
      throw new Error('Uso — npm run elevenlabs -- voices|quota|usage|estimate|run|stage');
  }
}

try {
  await main();
} catch (error) {
  console.error(error instanceof z.ZodError ? 'Dados inválidos para o contrato da integração' :
    error instanceof SyntaxError ? 'JSON inválido' : error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
