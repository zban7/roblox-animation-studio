import {z} from 'zod';

const seconds = z.number().nonnegative();
const id = z.string().regex(/^[a-zA-Z0-9_-]{1,80}$/);
const frame = z.number().int().nonnegative();
export const digest = z.string().regex(/^[a-f0-9]{64}$/);

export const wordSchema = z.object({
  text: z.string().min(1), start: seconds, end: seconds, speaker: id.optional(),
}).refine(word => word.end >= word.start, 'Invalid word time');

export const recordedAudioSchema = z.object({
  clips: z.array(z.object({
    asset: digest,
    from: frame,
    durationSeconds: z.number().positive(),
    volume: z.number().min(0).max(1).default(1),
    words: z.array(wordSchema),
    anchors: z.array(z.object({id, word: frame})).default([]),
  }).superRefine((clip, ctx) => {
    if (clip.words.some((word, index) => word.end > clip.durationSeconds + 0.1 ||
        (index > 0 && word.start < clip.words[index - 1].start))) {
      ctx.addIssue({code: 'custom', path: ['words'], message: 'Word timings outside the clip or out of order'});
    }
    if (clip.anchors.some(anchor => anchor.word >= clip.words.length)) {
      ctx.addIssue({code: 'custom', path: ['anchors'], message: 'Action refers to an unavailable word'});
    }
  })),
});
export type RecordedAudioProps = z.input<typeof recordedAudioSchema>;
export type Word = z.infer<typeof wordSchema>;

export function compileAudioPlan(input: RecordedAudioProps, fps: number) {
  if (!Number.isSafeInteger(fps) || fps <= 0) throw new Error('Invalid audio plan fps');
  const {clips} = recordedAudioSchema.parse(input);
  return clips.map(clip => {
    const durationInFrames = Math.ceil(clip.durationSeconds * fps);
    const at = (sec: number) => clip.from + Math.min(durationInFrames - 1, Math.floor(sec * fps));
    const to = (sec: number) => clip.from + Math.min(durationInFrames, Math.ceil(sec * fps));
    const words = clip.words.map(word => ({...word, from: at(word.start), to: Math.max(at(word.start) + 1, to(word.end))}));
    const phrases: {from: number; to: number; text: string; speaker?: string}[] = [];
    let phrase: (typeof words)[number][] = [];
    function finishPhrase() {
      const [first] = phrase;
      if (!first) return;
      const last = phrase[phrase.length - 1];
      phrases.push({from: first.from, to: last.to, text: phrase.map(word => word.text).join(' '), speaker: first.speaker});
      phrase = [];
    }
    for (const word of words) {
      if (phrase.length && (word.speaker !== phrase[0].speaker || word.start - phrase[phrase.length - 1].end > 0.45)) {
        finishPhrase();
      }
      phrase.push(word);
      if (phrase.length === 7 || /[.!?…][”"]?$/.test(word.text)) finishPhrase();
    }
    finishPhrase();
    const actions = clip.anchors.map(anchor => ({id: anchor.id, frame: words[anchor.word].from}));
    return {...clip, durationInFrames, words, phrases, actions};
  });
}
