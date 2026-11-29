import {createHash, randomUUID} from 'node:crypto';
import {createReadStream} from 'node:fs';
import {appendFile, chmod, copyFile, mkdir, mkdtemp, readFile, rename, rm, stat, writeFile} from 'node:fs/promises';
import {join, resolve} from 'node:path';
import type {ElevenLabsClient} from '@elevenlabs/elevenlabs-js';
import {z} from 'zod';
import {digest, recordedAudioSchema, wordSchema} from '../../src/audio-plan.ts';
import {endpointPayload} from './contracts.ts';
import type {Request} from './contracts.ts';
import {convertAudio, mediaDuration} from './media.ts';
import {ProviderError, requestMedia} from './provider.ts';
import type {Usage} from './provider.ts';

const metadataSchema = z.object({
  kind: z.enum(['speech', 'dialogue', 'sfx', 'transcription']),
  words: z.array(wordSchema),
  durationSeconds: z.number().positive(),
  transcript: z.object({text: z.string(), language: z.string()}).optional(),
});

async function hashFile(path: string) {
  const hash = createHash('sha256');
  for await (const chunk of createReadStream(path)) hash.update(chunk);
  return hash.digest('hex');
}

export async function prepareRequest(request: Request, inputDirectory: string) {
  const payload = endpointPayload(request);
  let source: {path: string; sha256: string; seconds: number} | undefined;
  const {job} = request;
  if (job.kind === 'transcription') {
    const path = resolve(inputDirectory, job.file);
    if (!(await stat(path)).isFile()) throw new Error('A origem precisa ser um arquivo regular');
    const seconds = mediaDuration(path);
    source = {path, sha256: await hashFile(path), seconds};
  }
  const units = job.kind === 'speech' ? [...job.text].length :
    job.kind === 'dialogue' ? job.lines.reduce((count, line) => count + [...line.text].length, 0) :
      job.kind === 'sfx' ? job.seconds : source!.seconds / 60;
  const unit = job.kind === 'speech' || job.kind === 'dialogue' ? 'characters' :
    job.kind === 'sfx' ? 'seconds' : 'minutes';
  const key = createHash('sha256').update(JSON.stringify({
    version: 1, payload, source: source?.sha256,
  })).digest('hex');
  const estimatedCredits = Math.ceil(units * request.pricing.creditsPerUnit);
  if (!Number.isSafeInteger(estimatedCredits)) throw new Error('Estimativa inválida');
  return {key, payload, source, units, unit, estimatedCredits, pricing: request.pricing};
}

type Prepared = Awaited<ReturnType<typeof prepareRequest>>;

function codeOf(error: unknown) {
  return (error as NodeJS.ErrnoException | undefined)?.code;
}

async function cached(root: string, key: string) {
  const dir = join(root, digest.parse(key));
  try {
    await stat(dir);
  } catch (error) {
    if (codeOf(error) === 'ENOENT') return undefined;
    throw error;
  }
  const result = metadataSchema.parse(JSON.parse(await readFile(join(dir, 'result.json'), 'utf8')));
  if (result.kind !== 'transcription' && !(await stat(join(dir, 'clip.wav'))).isFile()) {
    throw new Error('Áudio ausente do cache');
  }
  return result;
}

export async function estimate(root: string, prepared: Prepared) {
  const hit = Boolean(await cached(root, prepared.key));
  return {
    asset: prepared.key, operation: prepared.payload.kind, cacheHit: hit, units: prepared.units,
    unit: prepared.unit, estimatedCredits: hit ? 0 : prepared.estimatedCredits,
    quote: prepared.pricing.reference,
  };
}

export async function runJob(
  root: string,
  prepared: Prepared,
  approvedCredits: number,
  provider: () => ElevenLabsClient,
): Promise<Awaited<ReturnType<typeof estimate>> & Usage> {
  const {key, payload, source} = prepared;
  const cost = await estimate(root, prepared);
  if (cost.cacheHit) return cost;
  if (!Number.isSafeInteger(approvedCredits) || approvedCredits < cost.estimatedCredits) {
    throw new Error(`A estimativa de ${cost.estimatedCredits} créditos excede o limite autorizado`);
  }

  await mkdir(root, {recursive: true, mode: 0o700});
  const reservation = join(root, `${key}.pending`);
  try {
    await mkdir(reservation, {mode: 0o700});
  } catch (error) {
    if (codeOf(error) === 'EEXIST') {
      throw new Error(`Pedido em execução ou pendente de conciliação — ${key}`);
    }
    throw error;
  }

  let sent = false;
  let keepReservation = false;
  let temporary: string | undefined;
  let consumed: Usage = {};
  const journal = join(root, 'usage.jsonl');
  const attempt = randomUUID();
  const record = (status: string, httpStatus?: number) => appendFile(journal, JSON.stringify({
    time: new Date().toISOString(), attempt, asset: key, status, httpStatus,
    operation: payload.kind, estimatedCredits: cost.estimatedCredits, approvedCredits, ...consumed,
  }) + '\n', {mode: 0o600});

  try {
    if (await cached(root, key)) return {...cost, cacheHit: true, estimatedCredits: 0};
    const client = provider();
    temporary = await mkdtemp(join(root, '.working-'));
    const mp3 = join(temporary, 'raw.mp3');
    const upload = join(temporary, 'input.flac');
    const output = join(temporary, 'clip.wav');
    if (source) {
      convertAudio(source.path, upload, 'transcription');
      if (source.sha256 !== await hashFile(source.path)) throw new Error('A mídia mudou depois da estimativa');
      const finalCost = Math.ceil(mediaDuration(upload) / 60 * prepared.pricing.creditsPerUnit);
      if (finalCost > cost.estimatedCredits) {
        throw new Error('A duração do áudio extraído excede a estimativa. Confira a fonte antes de reenviar.');
      }
    }

    await record('sending');
    sent = true;
    const result = await requestMedia(client, payload, upload, async metrics => {
      consumed = metrics;
      await record('received');
    });

    let durationSeconds: number;
    if (source) {
      durationSeconds = mediaDuration(upload);
      await rm(upload);
    } else {
      if (result.audio) await writeFile(mp3, result.audio, {mode: 0o600});
      convertAudio(mp3, output, 'review');
      durationSeconds = mediaDuration(output);
      await rm(mp3);
    }
    const metadata = metadataSchema.parse({
      kind: payload.kind, words: result.words, transcript: result.transcript, durationSeconds,
    });
    await writeFile(join(temporary, 'result.json'), JSON.stringify(metadata, null, 2), {mode: 0o600});
    await rename(temporary, join(root, key));
    await record('complete');
    return {...cost, ...consumed};
  } catch (error) {
    const status = error instanceof ProviderError ? error.status : undefined;
    const rejected = status !== undefined && [400, 401, 403, 404, 422, 429].includes(status);
    keepReservation = sent && !rejected;
    if (sent) await record(rejected ? 'rejected' : 'reconcile', status);
    throw error;
  } finally {
    if (temporary) await rm(temporary, {recursive: true, force: true});
    if (!keepReservation) await rm(reservation, {recursive: true, force: true});
  }
}

export async function stageAudio(root: string, key: string, publicDirectory: string) {
  const result = await cached(root, key);
  if (!result) throw new Error('Artefato ausente do cache');
  if (result.kind === 'transcription') throw new Error('Uma transcrição tem JSON e nenhuma faixa de áudio gerada');
  const props = recordedAudioSchema.parse({clips: [{
    asset: key, from: 0, durationSeconds: result.durationSeconds, words: result.words,
  }]});
  const destination = join(publicDirectory, 'generated');
  await mkdir(destination, {recursive: true});
  const temporary = await mkdtemp(join(destination, '.stage-'));
  try {
    const staged = join(temporary, 'clip.wav');
    await copyFile(join(root, key, 'clip.wav'), staged);
    await chmod(staged, 0o600);
    await rename(staged, join(destination, `${key}.wav`));
  } finally {
    await rm(temporary, {recursive: true, force: true});
  }
  return props;
}
