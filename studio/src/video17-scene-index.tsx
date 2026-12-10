import {createElement, Fragment} from 'react';
import {Composition, registerRoot} from 'remotion';
import {Video17Scene} from './Video17Scene.tsx';
import {video17Profiles} from './video17-scene-profiles.ts';

registerRoot(() => createElement(Fragment, null,
  ...video17Profiles.map(profile => createElement(Composition, {
    ...profile,
    key: profile.id,
    component: Video17Scene,
  })),
));
