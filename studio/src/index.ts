import {createElement} from 'react';
import {Composition, registerRoot} from 'remotion';
import {demo} from './demo.ts';
import {Proof} from './Proof.tsx';

registerRoot(() => createElement(Composition, {
  id: 'LobbyProof',
  component: Proof,
  width: 1080,
  height: 1920,
  fps: demo.fps,
  durationInFrames: demo.duration,
}));
