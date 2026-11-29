import {AnimationMixer, LoopOnce, Mesh, Vector3} from 'three';
import type {AnimationClip, Object3D} from 'three';
import type {Timeline} from './timeline.ts';

type Expression = Timeline['faces'][number]['expression'];

export function createCharacterSampler(character: Object3D, clips: AnimationClip[]) {
  const faces = new Map<Expression, Object3D>();
  const sockets: Object3D[] = [];
  character.traverse(object => {
    const expression = object.userData.expression as Expression | undefined;
    if (expression) faces.set(expression, object);
    if (object.userData.socket === 'grip') sockets.push(object);
    if (object instanceof Mesh) {
      object.castShadow = !expression;
      object.receiveShadow = !expression;
    }
  });
  const [socket] = sockets;
  if (sockets.length !== 1 || !faces.has('smile') || !faces.has('worry') || !faces.has('joy') || clips.length === 0) {
    throw new Error('Character is missing grip, expression decals or animation clips');
  }

  const mixer = new AnimationMixer(character);
  const actions = clips.map(clip => {
    const action = mixer.clipAction(clip).setLoop(LoopOnce, 1).play();
    action.clampWhenFinished = true;
    action.paused = true;
    return {action, duration: clip.duration};
  });

  return {
    sample(seconds: number, expression: Expression) {
      for (const {action, duration} of actions) action.time = Math.min(seconds, duration);
      mixer.update(0);
      for (const [name, decal] of faces) decal.visible = name === expression;
      character.updateWorldMatrix(true, true);
      return socket.getWorldPosition(new Vector3());
    },
  };
}
