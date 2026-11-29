import {z} from 'zod';

const entry = z.object({
  path: z.string().regex(/^models\/[a-z0-9-]+\.glb$/),
  role: z.enum(['character', 'set']),
  basis: z.literal('gltf-y-up-meters'),
});
export const models = z.record(z.string(), entry).parse({
  courier: {path: 'models/courier.glb', role: 'character', basis: 'gltf-y-up-meters'},
  lobby: {path: 'models/lobby.glb', role: 'set', basis: 'gltf-y-up-meters'},
});

export const audio = {
  step: 'audio/step.wav',
  notice: 'audio/notice.wav',
  pick: 'audio/pick.wav',
};
