import {z} from 'zod';

const frame = z.number().int().nonnegative();
const cue = z.enum(['step', 'notice', 'pick']);
const expression = z.enum(['smile', 'worry', 'joy']);
const vec3 = z.tuple([z.number(), z.number(), z.number()]);

export const timelineSchema = z.object({
  fps: z.number().int().positive(),
  duration: z.number().int().positive(),
  shots: z.array(z.object({frame, from: vec3, to: vec3, target: vec3, fov: z.number().gt(0).lt(180)})).min(1),
  faces: z.array(z.object({frame, expression})).min(1),
  captions: z.array(z.object({frame, end: frame, text: z.string().min(1)})),
  sounds: z.array(z.object({frame, cue})),
  grip: frame,
}).superRefine((plan, ctx) => {
  if (plan.shots[0]?.frame !== 0 || plan.faces[0]?.frame !== 0) {
    ctx.addIssue({code: 'custom', message: 'Initial camera and expression must start at frame zero'});
  }
  for (const key of ['shots', 'faces', 'captions', 'sounds'] as const) {
    let previous = -1;
    for (const item of plan[key]) {
      if (item.frame <= previous || item.frame >= plan.duration) {
        ctx.addIssue({code: 'custom', path: [key], message: 'Frames must be increasing and inside the composition'});
      }
      previous = item.frame;
    }
  }
  for (const [i, caption] of plan.captions.entries()) {
    if (caption.end <= caption.frame || caption.end > (plan.captions[i + 1]?.frame ?? plan.duration)) {
      ctx.addIssue({code: 'custom', path: ['captions', i], message: 'Invalid or overlapping caption interval'});
    }
  }
  if (plan.grip >= plan.duration) ctx.addIssue({code: 'custom', path: ['grip'], message: 'Grip outside composition'});
});

export type Timeline = z.infer<typeof timelineSchema>;

export function evaluate(plan: Timeline, frame: number) {
  if (!Number.isInteger(frame) || frame < 0 || frame >= plan.duration) throw new RangeError('Frame outside timeline');
  const index = plan.shots.findLastIndex(shot => shot.frame <= frame);
  const shot = plan.shots[index];
  const end = plan.shots[index + 1]?.frame ?? plan.duration;
  const progress = (frame - shot.frame) / Math.max(1, end - shot.frame - 1);
  const ease = progress * progress * (3 - 2 * progress);
  return {
    seconds: frame / plan.fps,
    shot,
    ease,
    face: plan.faces.findLast(beat => beat.frame <= frame)!.expression,
    caption: plan.captions.find(beat => beat.frame <= frame && frame < beat.end)?.text,
    holding: frame >= plan.grip,
  };
}
