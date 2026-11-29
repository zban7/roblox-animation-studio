import {demo} from './demo.ts';
import {timelineSchema} from './timeline.ts';

const productionFps = 30;
const toProductionFrame = (sourceFrame: number) => Math.round(sourceFrame * productionFps / demo.fps);

export const productionDemo = timelineSchema.parse({
  fps: productionFps,
  duration: toProductionFrame(demo.duration),
  shots: demo.shots.map(shot => ({...shot, frame: toProductionFrame(shot.frame)})),
  faces: demo.faces.map(face => ({...face, frame: toProductionFrame(face.frame)})),
  captions: demo.captions.map(caption => ({
    ...caption,
    frame: toProductionFrame(caption.frame),
    end: toProductionFrame(caption.end),
  })),
  sounds: demo.sounds.map(sound => ({...sound, frame: toProductionFrame(sound.frame)})),
  grip: toProductionFrame(demo.grip),
});

export const renderProfiles = [
  {id: 'LobbyProof', width: 1080, height: 1920, fps: demo.fps, durationInFrames: demo.duration},
  {id: 'LobbyPreview', width: 540, height: 960, fps: productionFps, durationInFrames: productionDemo.duration},
  {id: 'LobbyFinal', width: 1080, height: 1920, fps: productionFps, durationInFrames: productionDemo.duration},
] as const;
