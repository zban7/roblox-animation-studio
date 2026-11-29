import {createElement, Fragment} from 'react';
import {Composition, registerRoot} from 'remotion';
import {renderProfiles} from './render-profiles.ts';
import {RecordedAudio} from './RecordedAudio.tsx';
import {compileAudioPlan, recordedAudioSchema} from './audio-plan.ts';
import type {RecordedAudioProps} from './audio-plan.ts';
import {Proof} from './Proof.tsx';

registerRoot(() => createElement(Fragment, null,
  ...renderProfiles.map(profile => createElement(Composition, {...profile, key: profile.id, component: Proof})),
  createElement(Composition<typeof recordedAudioSchema, RecordedAudioProps>, {
    id: 'AudioReview',
    component: RecordedAudio,
    width: 540,
    height: 960,
    fps: 30,
    durationInFrames: 1,
    schema: recordedAudioSchema,
    defaultProps: {clips: []},
    calculateMetadata: ({props}) => ({
      durationInFrames: compileAudioPlan(props, 30)
        .reduce((end, clip) => Math.max(end, clip.from + clip.durationInFrames), 1),
    }),
  }),
));
