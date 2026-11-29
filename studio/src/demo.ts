import {timelineSchema} from './timeline.ts';

export const demo = timelineSchema.parse({
  fps: 24,
  duration: 240,
  shots: [
    {frame: 0, from: [4.7, 2.9, 5.6], to: [3.6, 2.55, 5.3], target: [-0.1, 1.35, -1.6], fov: 39},
    {frame: 83, from: [-2.35, 2.42, 3.5], to: [-1.7, 2.32, 3.1], target: [-0.28, 1.96, 0.38], fov: 42},
    {frame: 129, from: [2, 2.45, 4.7], to: [0.75, 2.55, 4.35], target: [-0.49, 1.99, 0.25], fov: 43},
  ],
  faces: [
    {frame: 0, expression: 'smile'}, {frame: 86, expression: 'worry'}, {frame: 152, expression: 'joy'},
  ],
  captions: [
    {frame: 82, end: 123, text: 'Wo ist das Paket?'},
    {frame: 152, end: 224, text: 'Da ist es ja!'},
  ],
  sounds: [
    {frame: 18, cue: 'step'}, {frame: 34, cue: 'step'}, {frame: 50, cue: 'step'},
    {frame: 65, cue: 'step'}, {frame: 86, cue: 'notice'}, {frame: 128, cue: 'pick'},
  ],
  grip: 128,
});
