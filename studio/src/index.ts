import {createElement, Fragment} from 'react';
import {Composition, registerRoot} from 'remotion';
import {renderProfiles} from './render-profiles.ts';
import {Proof} from './Proof.tsx';

registerRoot(() => createElement(Fragment, null, renderProfiles.map(profile =>
  createElement(Composition, {...profile, key: profile.id, component: Proof})
)));
