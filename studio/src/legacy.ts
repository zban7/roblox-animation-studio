import {z} from 'zod';

const coordinate = z.tuple([z.number(), z.number()]);
const time = z.number().nonnegative();
const name = z.string().min(1);
const person = z.looseObject({
  name, at: coordinate.optional(), yaw: z.number().optional(),
  face: name.optional(),
});
const namedItem = z.looseObject({name: name.optional()});
const story = z.looseObject({
  title: name,
  fps: z.number().int().positive().default(24),
  cast: z.array(person),
  scenes: z.array(z.looseObject({
    seconds: z.number().positive(),
    fps: z.number().int().positive().optional(),
    cast: z.array(person),
    props: z.array(namedItem).optional(),
    creatures: z.array(namedItem).optional(),
    beats: z.array(z.looseObject({
      t: time, who: name, face: name.optional(), say: z.string().optional(),
      talk: time.optional(),
    })).default([]),
    shots: z.array(z.looseObject({t: time, kind: name, on: z.array(name).optional()})).default([]),
  })).min(1),
});

export function toThreePosition(x: number, y: number, z = 0): [number, number, number] {
  return [x * 0.5, z * 0.5, y === 0 ? 0 : -y * 0.5];
}

export function legacyFrame(seconds: number, fps: number) {
  const scaled = seconds * fps;
  const lower = Math.floor(scaled);
  return scaled - lower === 0.5 ? lower + lower % 2 : Math.round(scaled);
}

export function adaptLegacyStory(input: unknown) {
  const source = story.parse(input);
  const cast = new Map(source.cast.map(person => [person.name, person]));
  if (cast.size !== source.cast.length) throw new Error('Duplicate story cast name');
  let startFrame = 0;
  let startSeconds = 0;
  const scenes = source.scenes.map((scene, index) => {
    const fps = scene.fps ?? source.fps;
    const duration = legacyFrame(scene.seconds, fps);
    if (duration === 0) throw new Error(`Scene ${index + 1} has no frames`);
    const local = new Set(scene.cast.map(person => person.name));
    if (local.size !== scene.cast.length) throw new Error(`Scene ${index + 1} has duplicate cast`);
    const actors = scene.cast.map(person => {
      const base = cast.get(person.name);
      if (!base) throw new Error(`Undeclared actor: ${person.name}`);
      const merged = {...base, ...person};
      return {
        id: person.name,
        position: toThreePosition(...(merged.at ?? [0, 0])),
        yaw: (merged.yaw ?? 0) * Math.PI / 180,
        source: merged,
      };
    });
    const frameAt = (seconds: number) => {
      const frame = legacyFrame(seconds, fps);
      if (frame >= duration) throw new Error(`Event outside scene ${index + 1}: ${seconds}s`);
      return frame;
    };
    const diagnostics: string[] = [];
    const beats = scene.beats.map(beat => {
      if (!local.has(beat.who)) throw new Error(`Actor outside scene: ${beat.who}`);
      for (const key of Object.keys(beat)) {
        if (!['t', 'who', 'face', 'say', 'talk'].includes(key)) diagnostics.push(`beat.${key}: ${beat.who} @ ${beat.t}s`);
      }
      return {frame: frameAt(beat.t), source: beat};
    }).sort((a, b) => a.frame - b.frame);
    const otherSubjects = new Set([
      ...(scene.props ?? []), ...(scene.creatures ?? []),
    ].map(item => item.name));
    const shots = scene.shots.map(shot => {
      for (const id of shot.on ?? []) {
        if (local.has(id)) continue;
        if (!otherSubjects.has(id)) throw new Error(`Camera subject outside scene: ${id}`);
        diagnostics.push(`shot.nonActorSubject: ${id} @ ${shot.t}s`);
      }
      for (const key of Object.keys(shot)) {
        if (!['t', 'kind', 'on'].includes(key)) diagnostics.push(`shot.${key} @ ${shot.t}s`);
      }
      return {frame: frameAt(shot.t), source: shot};
    }).sort((a, b) => a.frame - b.frame);
    const result = {
      startFrame, startSeconds, fps, duration, actors, beats, shots, diagnostics,
      set: scene.set ?? source.set ?? {preset: 'classroom'}, source: scene,
    };
    startSeconds += duration / fps;
    startFrame = legacyFrame(startSeconds, source.fps);
    return result;
  });
  return {version: 1 as const, fps: source.fps, duration: startFrame, scenes, source};
}
