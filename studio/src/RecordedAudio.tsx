import {useMemo} from 'react';
import {Audio} from '@remotion/media';
import {AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {compileAudioPlan} from './audio-plan.ts';
import type {RecordedAudioProps} from './audio-plan.ts';

export function RecordedAudio({clips: audio}: RecordedAudioProps) {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const clips = useMemo(() => compileAudioPlan({clips: audio}, fps), [audio, fps]);
  const visible = clips.flatMap(clip => clip.phrases.filter(phrase => frame >= phrase.from && frame < phrase.to));
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    {clips.map((clip, index) => <Sequence
      key={index}
      from={clip.from}
      durationInFrames={clip.durationInFrames}
      layout="none"
    >
      <Audio src={staticFile(`generated/${clip.asset}.wav`)} volume={clip.volume} />
    </Sequence>)}
    {visible.length > 0 && <div style={{
      position: 'absolute', bottom: '8%', left: '7%', right: '7%', textAlign: 'center',
      color: 'white', font: '600 42px system-ui, sans-serif', textShadow: '0 2px 6px black',
    }}>
      {visible.map((phrase, index) => <div key={index}>{phrase.text}</div>)}
    </div>}
  </AbsoluteFill>;
}
