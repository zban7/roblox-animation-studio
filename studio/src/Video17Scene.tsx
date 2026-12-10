import {Audio} from '@remotion/media';
import {useGLTF} from '@react-three/drei';
import {RoundedBox} from '@react-three/drei';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import {useLayoutEffect, useMemo} from 'react';
import {AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {
  ACESFilmicToneMapping, AnimationMixer, BoxGeometry, Group, LoopRepeat, MathUtils,
  Mesh, MeshStandardMaterial, PCFShadowMap, PerspectiveCamera, Vector3,
} from 'three';
import {clone as cloneSkeleton} from 'three/addons/utils/SkeletonUtils.js';

const PHONE = 'models/original/video17-device.glb';
const AVATAR = 'models/private-test/BlockBuddy.glb';
const EASE = (a: number, b: number, t: number) => {
  const x = MathUtils.clamp((t - a) / (b - a), 0, 1);
  return x * x * (3 - 2 * x);
};

function CameraMove({frame, fps}: {frame: number; fps: number}) {
  const {camera, invalidate} = useThree();
  const seconds = frame / fps;
  const pull = EASE(4.45, 7.65, seconds);
  const push = EASE(0.25, 2.5, seconds);
  useLayoutEffect(() => {
    if (!(camera instanceof PerspectiveCamera)) throw new Error('Video17 needs a perspective camera');
    const near = new Vector3(-0.2 + 0.12 * push, -0.12, 5.55 - 0.95 * push);
    const far = new Vector3(0.08, 0.08, 12.8);
    camera.position.copy(near.lerp(far, pull));
    camera.fov = MathUtils.lerp(36, 31, pull);
    camera.lookAt(-0.08, MathUtils.lerp(-0.68, 0.07, pull), -0.18);
    camera.updateProjectionMatrix();
    invalidate();
  }, [camera, frame, invalidate, pull, push]);
  return null;
}

function Buddy({frame, fps}: {frame: number; fps: number}) {
  const {scene, animations} = useGLTF(staticFile(AVATAR));
  const actor = useMemo(() => {
    const instance = cloneSkeleton(scene) as Group;
    instance.traverse(object => {
      if (object instanceof Mesh) {
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });
    instance.scale.setScalar(0.29);
    instance.position.set(-0.33, -1.52, 0.2);
    instance.rotation.y = 0.26;
    // The downloaded rig's shoulder motion is subtle at phone-screen scale.
    // Add a small authored forearm to make the farewell readable in the shot.
    const waveArm = new Group();
    waveArm.name = 'Video17_WaveArm';
    waveArm.position.set(0.58, 1.58, 0.34);
    const sleeve = new Mesh(new BoxGeometry(0.42, 0.5, 0.34), new MeshStandardMaterial({color: '#087b7d', roughness: 0.56}));
    sleeve.position.y = -0.23;
    sleeve.castShadow = true;
    const wrist = new Group();
    wrist.position.y = -0.45;
    const forearm = new Mesh(new BoxGeometry(0.31, 0.43, 0.29), new MeshStandardMaterial({color: '#e4ad7e', roughness: 0.62}));
    forearm.position.y = -0.21;
    forearm.castShadow = true;
    const hand = new Mesh(new BoxGeometry(0.31, 0.24, 0.3), new MeshStandardMaterial({color: '#e9b88c', roughness: 0.58}));
    hand.position.y = -0.51;
    hand.castShadow = true;
    wrist.add(forearm, hand);
    waveArm.add(sleeve, wrist);
    instance.add(waveArm);
    return {instance, waveArm, wrist};
  }, [scene]);
  const mixer = useMemo(() => {
    const idle = animations.find(animation => animation.name === 'BB_Idle_Loop');
    if (!idle) throw new Error('BlockBuddy model did not expose BB_Idle_Loop');
    const value = new AnimationMixer(actor.instance);
    value.clipAction(idle).setLoop(LoopRepeat, Infinity).play();
    return {value, duration: idle.duration};
  }, [actor, animations]);
  useLayoutEffect(() => {
    mixer.value.setTime((frame / fps) % mixer.duration);
    const seconds = frame / fps;
    const wave = EASE(2.65, 3.15, seconds) * (1 - EASE(4.15, 4.45, seconds));
    actor.waveArm.rotation.z = 2.32 * wave;
    actor.wrist.rotation.z = Math.sin(seconds * 9) * 0.42 * wave;
    const builtInWaveSide = actor.instance.getObjectByName('arm.L');
    if (builtInWaveSide) builtInWaveSide.scale.setScalar(0.001);
    const head = actor.instance.getObjectByName('head');
    if (head) head.rotation.y = MathUtils.lerp(-0.18, 0.28, EASE(0.35, 2.1, frame / fps));
    actor.instance.updateMatrixWorld(true);
  }, [actor, frame, fps, mixer]);
  return <primitive object={actor.instance} dispose={null} />;
}

function FrameAndHand() {
  const {scene} = useGLTF(staticFile(PHONE));
  const device = useMemo(() => {
    const instance = scene.clone(true) as Group;
    instance.traverse(object => {
      if (object instanceof Mesh) {
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });
    return instance;
  }, [scene]);
  return <primitive object={device} />;
}

function Box({position, size, color, roughness = 0.78, emissive, intensity = 0}: {
  position: [number, number, number]; size: [number, number, number]; color: string;
  roughness?: number; emissive?: string; intensity?: number;
}) {
  return <mesh position={position} castShadow receiveShadow>
    <boxGeometry args={size} />
    <meshStandardMaterial color={color} roughness={roughness} emissive={emissive ?? '#000000'} emissiveIntensity={intensity} />
  </mesh>;
}

function HandGrip() {
  return <group>
    <RoundedBox position={[0, 0, -0.23]} args={[2.68, 4.82, 0.2]} radius={0.42} smoothness={5}>
      <meshStandardMaterial color="#82452f" roughness={0.76} />
    </RoundedBox>
    <RoundedBox position={[0, -1.98, -0.28]} args={[1.95, 0.68, 0.42]} radius={0.26} smoothness={5} castShadow>
      <meshStandardMaterial color="#82452f" roughness={0.76} />
    </RoundedBox>
    <RoundedBox position={[0, -1.24, -0.73]} args={[1.82, 0.94, 0.78]} radius={0.31} smoothness={5} castShadow>
      <meshStandardMaterial color="#142c49" roughness={0.86} />
    </RoundedBox>
    {[-1.02, -0.84, -0.66].map((y, index) => <RoundedBox key={y}
      position={[-1.08, y, 0.13]} rotation={[0, 0, -0.12 + index * 0.08]}
      args={[0.3, 0.53, 0.24]} radius={0.14} smoothness={4} castShadow>
      <meshStandardMaterial color="#a86648" roughness={0.72} />
    </RoundedBox>)}
    <RoundedBox position={[1.0, -0.72, 0.29]} rotation={[0, 0, 0.32]}
      args={[0.38, 1.13, 0.25]} radius={0.18} smoothness={5} castShadow>
      <meshStandardMaterial color="#a86648" roughness={0.72} />
    </RoundedBox>
    <pointLight position={[0, 0.2, 0.75]} color="#73a9ec" intensity={0.24} distance={3.5} />
  </group>;
}

function NightWindow({frame, fps}: {frame: number; fps: number}) {
  const glow = EASE(3.5, 4.7, frame / fps);
  const stars = useMemo(() => Array.from({length: 16}, (_, i) => ({
    x: -0.2 + ((i * 37) % 100) / 100 * 0.8,
    y: 0.45 + ((i * 61) % 100) / 100 * 0.95,
    radius: 0.008 + (i % 3) * 0.003,
    phase: i * 0.81,
  })), []);
  return <group>
    <Box position={[0.55, 0.99, -0.365]} size={[0.91, 1.53, 0.035]} color="#253349" roughness={0.42} />
    <Box position={[0.55, 0.99, -0.34]} size={[0.78, 1.39, 0.025]} color="#0a2445" emissive="#153c71" intensity={0.45 + glow * 0.38} roughness={0.2} />
    <Box position={[0.55, 0.99, -0.317]} size={[0.045, 1.42, 0.04]} color="#b27c55" roughness={0.55} />
    <Box position={[0.55, 0.99, -0.317]} size={[0.81, 0.045, 0.04]} color="#b27c55" roughness={0.55} />
    <Box position={[0.55, 0.99, -0.31]} size={[0.04, 1.4, 0.05]} color="#b27c55" roughness={0.55} />
    <Box position={[0.55, 0.99, -0.31]} size={[0.81, 0.04, 0.05]} color="#b27c55" roughness={0.55} />
    {stars.map((star, index) => <mesh key={index} position={[star.x, star.y, -0.288]}>
      <sphereGeometry args={[star.radius, 8, 6]} />
      <meshBasicMaterial color={index % 4 === 0 ? '#ffce7e' : '#c3e5ff'} transparent opacity={0.55 + 0.4 * Math.sin(frame / fps * 2.1 + star.phase)} />
    </mesh>)}
    <pointLight position={[0.55, 0.95, -0.07]} color="#78a9ed" intensity={0.38 + glow * 0.5} distance={2.6} decay={2} />
  </group>;
}

function Bedroom({frame, fps}: {frame: number; fps: number}) {
  const glow = EASE(3.5, 4.7, frame / fps);
  return <group>
    <Box position={[0, 0, -0.62]} size={[2.08, 3.9, 0.12]} color="#293846" />
    <Box position={[-1.01, 0, -0.23]} size={[0.08, 3.8, 0.76]} color="#182430" />
    <Box position={[1.01, 0, -0.23]} size={[0.08, 3.8, 0.76]} color="#182430" />
    <Box position={[0, -1.83, -0.22]} size={[2.08, 0.11, 0.8]} color="#513e39" roughness={0.88} />
    <Box position={[0, 1.86, -0.22]} size={[2.08, 0.1, 0.8]} color="#202b35" />
    {/* A bed, layered bedding and a bedside lamp give the screen-world physical depth. */}
    <Box position={[-0.52, -1.49, -0.02]} size={[1.08, 0.32, 0.57]} color="#b87957" roughness={0.91} />
    <Box position={[-0.52, -1.28, 0.015]} size={[1.03, 0.17, 0.54]} color="#d6bd9b" roughness={0.88} />
    <Box position={[-0.78, -1.16, 0.035]} size={[0.36, 0.15, 0.37]} color="#8ea8ae" roughness={0.84} />
    <Box position={[0.03, -1.49, 0.05]} size={[0.31, 0.36, 0.48]} color="#295b62" roughness={0.86} />
    <Box position={[-0.88, -0.98, -0.11]} size={[0.26, 0.48, 0.26]} color="#553d32" />
    <mesh position={[-0.88, -0.68, -0.11]} castShadow>
      <coneGeometry args={[0.22, 0.39, 8]} /><meshStandardMaterial color="#dda867" emissive="#f0a34b" emissiveIntensity={0.38 + glow * 0.32} roughness={0.6} />
    </mesh>
    <pointLight position={[-0.88, -0.58, -0.04]} color="#ffbd73" intensity={0.48} distance={1.6} decay={2} />
    <NightWindow frame={frame} fps={fps} />
    <Box position={[0, 0, -0.7]} size={[0.035, 3.6, 0.02]} color="#29384a" roughness={0.7} />
    <pointLight position={[0, 0.25, 0.38]} color="#ffcf9b" intensity={0.52 - glow * 0.24} distance={3.2} decay={2} />
  </group>;
}

export function Video17Scene() {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const ambience = staticFile('audio/video17-private-ambience.wav');
  const reveal = EASE(4.45, 7.65, frame / fps);
  return <AbsoluteFill style={{background: '#050b16'}}>
    <ThreeCanvas width={width} height={height} shadows={{type: PCFShadowMap}} frameloop="demand"
      gl={{antialias: true, toneMapping: ACESFilmicToneMapping, outputColorSpace: 'srgb'}}>
      <color attach="background" args={['#07101f']} />
      <fog attach="fog" args={['#07101f', 8, 20]} />
      <ambientLight intensity={0.58} color="#a8c1df" />
      <directionalLight position={[-3, 5, 6]} intensity={2.0} color="#ffddb6" castShadow
        shadow-mapSize={width === 540 ? [1024, 1024] : [2048, 2048]} shadow-camera-left={-4} shadow-camera-right={4}
        shadow-camera-top={5} shadow-camera-bottom={-5} shadow-normalBias={0.035} />
      <directionalLight position={[3, 1, -3]} intensity={0.82} color="#4f88cf" />
      <CameraMove frame={frame} fps={fps} />
      <group position={[0, 0, 0.86]}>
        <Bedroom frame={frame} fps={fps} />
        <Buddy frame={frame} fps={fps} />
      </group>
      <FrameAndHand />
      <HandGrip />
      {/* Low-contrast particulate in the real room appears only after the pull-back. */}
      {Array.from({length: 20}, (_, i) => <mesh key={i} position={[
        Math.sin(i * 2.4) * 2.1, Math.cos(i * 1.3) * 3.1, -1.5 - (i % 6) * 0.75,
      ]} scale={0.012 + (i % 3) * 0.006 * reveal}>
        <sphereGeometry args={[1, 6, 4]} /><meshBasicMaterial color="#9ec7ff" transparent opacity={0.35 * reveal} />
      </mesh>)}
    </ThreeCanvas>
    <Sequence from={0} durationInFrames={300} layout="none" name="private atmospheric score">
      <Audio src={ambience} volume={0.78} />
    </Sequence>
  </AbsoluteFill>;
}
