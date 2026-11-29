import {z} from 'zod';

const name = z.string().regex(/^[a-zA-Z0-9_-]{1,80}$/);
const unit = z.number().min(0).max(1);
const voiceId = z.string().regex(/^[a-zA-Z0-9_-]{1,120}$/);
const speechModels = z.enum(['eleven_multilingual_v2', 'eleven_v3', 'eleven_flash_v2_5', 'eleven_turbo_v2_5']);

const profile = z.strictObject({
  voiceId,
  model: speechModels.default('eleven_multilingual_v2'),
  settings: z.strictObject({
    stability: unit.optional(), similarityBoost: unit.optional(), style: unit.optional(),
    speed: z.number().min(0.7).max(1.2).optional(), useSpeakerBoost: z.boolean().optional(),
  }).optional(),
});

export const jobSchema = z.discriminatedUnion('kind', [
  z.strictObject({
    kind: z.literal('speech'), profile: name, text: z.string().trim().min(1).max(5000),
    seed: z.number().int().min(0).max(4294967295).optional(),
  }),
  z.strictObject({
    kind: z.literal('dialogue'),
    lines: z.array(z.strictObject({speaker: name, profile: name, text: z.string().trim().min(1).max(2000)})).min(2),
    stability: z.union([z.literal(0), z.literal(0.5), z.literal(1)]).optional(),
  }),
  z.strictObject({
    kind: z.literal('sfx'), text: z.string().trim().min(1).max(1500), seconds: z.number().min(0.5).max(30),
    influence: unit.default(0.3), loop: z.boolean().default(false),
  }),
  z.strictObject({
    kind: z.literal('transcription'), file: z.string().min(1),
    language: z.string().regex(/^[a-z]{3}$/).optional(), diarize: z.boolean().default(true),
  }),
]);

export const requestSchema = z.strictObject({
  voices: z.record(name, profile).default({}),
  job: jobSchema,
  pricing: z.strictObject({
    reference: z.string().trim().min(1).max(100),
    creditsPerUnit: z.number().positive(),
  }),
});

export type Request = z.infer<typeof requestSchema>;

export function endpointPayload(request: Request) {
  const {job, voices} = request;
  const getVoice = (key: string) => {
    if (!Object.hasOwn(voices, key)) throw new Error(`Perfil de voz inexistente — ${key}`);
    return voices[key];
  };

  switch (job.kind) {
    case 'speech': {
      const voice = getVoice(job.profile);
      const {settings, model, voiceId} = voice;
      if (model === 'eleven_v3' && settings &&
          (settings.style !== undefined || settings.useSpeakerBoost !== undefined ||
          (settings.stability !== undefined && ![0, 0.5, 1].includes(settings.stability)))) {
        throw new Error('Eleven v3 usa estabilidade 0, 0,5 ou 1. Use tags emocionais no texto e omita style e speaker boost.');
      }
      return {
        kind: job.kind, voiceId, labeling: job.profile, body: {
          text: job.text, modelId: model, outputFormat: 'mp3_44100_128' as const,
          languageCode: model === 'eleven_multilingual_v2' ? undefined : 'de',
          voiceSettings: settings, seed: job.seed,
        },
      };
    }
    case 'dialogue': {
      const inputs = job.lines.map(line => ({text: line.text, voiceId: getVoice(line.profile).voiceId}));
      if (inputs.reduce((n, input) => n + [...input.text].length, 0) > 2000 ||
          new Set(inputs.map(input => input.voiceId)).size > 10) {
        throw new Error('Limite de diálogo — 2.000 caracteres e 10 vozes por pedido');
      }
      return {
        kind: job.kind, speakers: job.lines.map(line => line.speaker),
        body: {
          inputs, modelId: 'eleven_v3', languageCode: 'de', outputFormat: 'mp3_44100_128' as const,
          settings: job.stability === undefined ? undefined : {stability: job.stability},
        },
      };
    }
    case 'sfx':
      return {kind: job.kind, body: {
        text: job.text, durationSeconds: job.seconds, modelId: 'eleven_text_to_sound_v2' as const,
        loop: job.loop, promptInfluence: job.influence, outputFormat: 'mp3_44100_128' as const,
      }};
    case 'transcription':
      return {kind: job.kind, body: {
        modelId: 'scribe_v2', languageCode: job.language, diarize: job.diarize,
        timestampsGranularity: 'word' as const,
      }};
  }
}

export type Payload = ReturnType<typeof endpointPayload>;
