import {createReadStream} from 'node:fs';
import {ElevenLabsClient, ElevenLabsError} from '@elevenlabs/elevenlabs-js';
import {z} from 'zod';
import {wordSchema} from '../../src/audio-plan.ts';
import type {Word} from '../../src/audio-plan.ts';
import type {Payload} from './contracts.ts';

const time = z.number().nonnegative();
const alignmentSchema = z.object({
  characters: z.array(z.string()),
  characterStartTimesSeconds: z.array(time),
  characterEndTimesSeconds: z.array(time),
}).refine(a => a.characters.length === a.characterStartTimesSeconds.length &&
  a.characters.length === a.characterEndTimesSeconds.length, 'Invalid character alignment');

const segmentSchema = z.object({
  startTimeSeconds: time, endTimeSeconds: time, dialogueInputIndex: z.number().int().nonnegative(),
});
const speechSchema = z.object({
  audioBase64: z.string().min(1),
  normalizedAlignment: alignmentSchema.nullish(), alignment: alignmentSchema.nullish(),
  voiceSegments: z.array(segmentSchema).optional(),
});

const keyIdErrorSchema = z.object({
  detail: z.object({status: z.literal('api_key_id_used_as_api_key')}),
});

export class ProviderError extends Error {
  readonly status?: number;

  constructor(status?: number, keyIdUsed = false) {
    super(keyIdUsed ? 'ElevenLabs HTTP 400 — vincule a chave de API da ElevenLabs no Vault. A API recebeu o ID da chave.' :
      status === 429 ? 'ElevenLabs HTTP 429 — aguarde o limite de taxa e confira o histórico' :
      status === 401 || status === 403 ? `ElevenLabs HTTP ${status} — verifique a credencial e as permissões` :
        status ? `ElevenLabs HTTP ${status} — consulte o estado do pedido na conta` :
          'Falha de transporte ou resposta no ElevenLabs. Reconcilie a conta antes de reenviar.');
    this.status = status;
  }
}

export function createProvider(apiKey: string | undefined, options: {fetch?: typeof fetch; timeoutSeconds?: number} = {}) {
  if (!apiKey?.trim()) throw new Error('Configure ELEVENLABS_API_KEY no ambiente seguro');
  const transport = options.fetch ?? globalThis.fetch;
  return new ElevenLabsClient({
    apiKey, maxRetries: 0, timeoutInSeconds: options.timeoutSeconds ?? 120, logging: {silent: true},
    fetch: (resource, init) => transport(resource, {...init, redirect: 'error'}),
  });
}

export async function safeApi<T>(call: () => Promise<T>): Promise<T> {
  try {
    return await call();
  } catch (error) {
    if (!(error instanceof ElevenLabsError)) throw new ProviderError();
    const keyIdUsed = error.statusCode === 400 && keyIdErrorSchema.safeParse(error.body).success;
    throw new ProviderError(error.statusCode, keyIdUsed);
  }
}

export function alignedWords(
  data: z.input<typeof speechSchema>,
  label: string | string[],
): Word[] {
  const parsed = speechSchema.parse(data);
  const alignment = parsed.normalizedAlignment ?? parsed.alignment;
  if (!alignment) throw new Error('A resposta de voz veio sem alinhamento');
  const {characters, characterStartTimesSeconds: starts, characterEndTimesSeconds: ends} = alignment;
  const words: Word[] = [];
  let text = '';
  let start = 0;
  let end = 0;
  function finish() {
    if (!text) return;
    const speaker = typeof label === 'string' ? label :
      label[parsed.voiceSegments?.find(segment =>
        (start + end) / 2 >= segment.startTimeSeconds && (start + end) / 2 <= segment.endTimeSeconds
      )?.dialogueInputIndex ?? -1];
    words.push(wordSchema.parse({text, start, end, speaker}));
    text = '';
  }
  for (const [index, char] of characters.entries()) {
    if (/^\s+$/.test(char)) {
      finish();
      continue;
    }
    if (!text) start = starts[index];
    text += char;
    end = ends[index];
  }
  finish();
  if (!words.length) throw new Error('A resposta de voz veio sem palavras temporizadas');
  return words;
}

export type Usage = {
  requestId?: string;
  reportedCharacterCount?: number;
  reportedCredits?: number;
};

function usage(headers: Headers): Usage {
  const count = (value: string | null) => value && /^\d+$/.test(value) && Number.isSafeInteger(Number(value))
    ? Number(value) : undefined;
  const requestId = headers.get('request-id') ?? headers.get('x-request-id');
  return {
    requestId: requestId && /^[\w-]{1,160}$/.test(requestId) ? requestId : undefined,
    reportedCharacterCount: count(headers.get('character-cost') ?? headers.get('x-character-count')),
    reportedCredits: count(headers.get('x-credit-cost')),
  };
}

export async function requestMedia(
  client: ElevenLabsClient,
  payload: Payload,
  upload: string,
  received: (usage: Usage) => Promise<void>,
) {
  switch (payload.kind) {
    case 'speech':
    case 'dialogue': {
      const isSpeech = payload.kind === 'speech';
      const {data, rawResponse} = await safeApi(async () => isSpeech
        ? client.textToSpeech.convertWithTimestamps(payload.voiceId, payload.body).withRawResponse()
        : client.textToDialogue.convertWithTimestamps(payload.body).withRawResponse());
      await received(usage(rawResponse.headers));
      const parsed = speechSchema.parse(data);
      const words = alignedWords(parsed, isSpeech ? payload.labeling : payload.speakers);
      return {audio: Buffer.from(parsed.audioBase64, 'base64'), words};
    }
    case 'sfx': {
      const {data, rawResponse} = await safeApi(() => client.textToSoundEffects.convert(payload.body).withRawResponse());
      await received(usage(rawResponse.headers));
      return {audio: Buffer.from(await new Response(data).arrayBuffer()), words: [] as Word[]};
    }
    case 'transcription': {
      const {data, rawResponse} = await safeApi(() => client.speechToText.convert({
        ...payload.body, file: createReadStream(upload),
      }).withRawResponse());
      await received(usage(rawResponse.headers));
      const result = z.object({
        text: z.string(), languageCode: z.string(),
        words: z.array(z.object({text: z.string(), type: z.string(), start: time.optional(),
          end: time.optional(), speakerId: z.string().optional()})),
      }).parse(data);
      const words = result.words.filter(word => word.type === 'word' && word.start !== undefined && word.end !== undefined)
        .map(word => wordSchema.parse({text: word.text, start: word.start, end: word.end, speaker: word.speakerId}));
      return {words, transcript: {text: result.text, language: result.languageCode}};
    }
  }
}
