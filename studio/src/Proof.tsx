import {useGLTF} from '@react-three/drei';
import {useThree} from '@react-three/fiber';
import {Audio} from '@remotion/media';
import {ThreeCanvas} from '@remotion/three';
import {useLayoutEffect, useMemo} from 'react';
import {AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MathUtils, Mesh, PCFShadowMap, PerspectiveCamera} from 'three';
import {createCharacterSampler} from './animation.ts';
import {audio, models} from './assets.ts';
import {demo} from './demo.ts';
import {productionDemo} from './render-profiles.ts';
import {evaluate} from './timeline.ts';

function Room() {
  const {scene} = useGLTF(staticFile(models.lobby.path));
  const room = useMemo(() => {
    const instance = scene.clone(true);
    instance.traverse(node => {
      if (node instanceof Mesh) node.castShadow = node.receiveShadow = true;
    });
    return instance;
  }, [scene]);
  return <primitive object={room} />;
}

type SceneState = ReturnType<typeof evaluate>;

function Courier({state}: {state: SceneState}) {
  const {scene, animations} = useGLTF(staticFile(models.courier.path));
  const actor = useMemo(() => {
    const instance = scene.clone(true);
    const sampler = createCharacterSampler(instance, animations);
    const rest = sampler.sample(demo.grip / demo.fps, 'worry');
    return {instance, sampler, rest};
  }, [scene, animations]);
  const hand = actor.sampler.sample(state.seconds, state.face);
  const center = (state.holding ? hand : actor.rest).clone();
  center.y += 0.085;
  return <>
    <primitive object={actor.instance} />
    <group position={center}>
      <mesh castShadow receiveShadow>
        <boxGeometry args={[0.39, 0.21, 0.31]} />
        <meshStandardMaterial color="#d89a56" roughness={0.74} />
      </mesh>
      <mesh position={[0, 0.107, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[0.095, 0.31]} />
        <meshStandardMaterial color="#ffe0a3" roughness={0.82} />
      </mesh>
      <mesh position={[0.07, 0.108, 0.045]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[0.085, 0.105]} />
        <meshStandardMaterial color="#fff3db" roughness={0.82} />
      </mesh>
    </group>
  </>;
}

function Camera({shot, ease}: Pick<SceneState, 'shot' | 'ease'>) {
  const {camera, invalidate} = useThree();
  useLayoutEffect(() => {
    if (!(camera instanceof PerspectiveCamera)) throw new Error('Perspective camera required');
    const [x, y, z] = shot.from.map((from, i) => MathUtils.lerp(from, shot.to[i], ease));
    camera.position.set(x, y, z);
    camera.fov = shot.fov;
    camera.lookAt(...shot.target);
    camera.updateProjectionMatrix();
    invalidate();
  }, [camera, ease, invalidate, shot]);
  return null;
}

export function Proof() {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const plan = fps === productionDemo.fps ? productionDemo : demo;
  const state = evaluate(plan, frame);
  const {caption} = state;

  return <AbsoluteFill style={{background: '#315360'}}>
    <ThreeCanvas width={width} height={height} shadows={{type: PCFShadowMap}} frameloop="demand" gl={{antialias: true}}>
      <color attach="background" args={['#315360']} />
      <hemisphereLight args={['#d4e9ff', '#936b5f', 2.0]} />
      <directionalLight position={[-3.1, 6.5, 4.5]} intensity={3.1} color="#ffe1b0" castShadow
        shadow-mapSize={width === 540 ? [1024, 1024] : [2048, 2048]} shadow-normalBias={0.05} shadow-bias={-0.00015} shadow-radius={3}
        shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} />
      <directionalLight position={[3.8, 4.2, -3.8]} intensity={1.15} color="#c6edff" />
      <Camera shot={state.shot} ease={state.ease} />
      <Room />
      <Courier state={state} />
    </ThreeCanvas>
    {caption && <div style={{
      position: 'absolute', bottom: '10%', left: '8%', right: '8%', textAlign: 'center',
      color: '#fff8e8', font: `700 ${Math.round(width * 0.069)}px system-ui, sans-serif`,
      textShadow: '0 2px 2px #101926, 0 3px 12px #101926',
    }}>{caption}</div>}
    {plan.sounds.map(({frame: start, cue}) => <Sequence key={start} from={start} layout="none" name={cue}>
      <Audio src={staticFile(audio[cue])} volume={cue === 'step' ? 0.4 : 0.65} />
    </Sequence>)}
  </AbsoluteFill>;
}
