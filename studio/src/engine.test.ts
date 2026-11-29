import assert from 'node:assert/strict';
import {readFile, readdir} from 'node:fs/promises';
import {test} from 'node:test';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {createCharacterSampler} from './animation.ts';
import {models} from './assets.ts';
import {demo} from './demo.ts';
import {adaptLegacyStory, legacyFrame, toThreePosition} from './legacy.ts';
import {productionDemo, renderProfiles} from './render-profiles.ts';
import {evaluate, timelineSchema} from './timeline.ts';

test('legacy fmt_skit resolves cast, default FPS, timing and unsupported fields', async () => {
  const file = new URL('../../skills/roblox-engine/engine/stories/fmt_skit/story.json', import.meta.url);
  const plan = adaptLegacyStory(JSON.parse(await readFile(file, 'utf8')));
  assert.equal(plan.fps, 24);
  assert.equal(plan.duration, 336);
  const [scene] = plan.scenes;
  assert.deepEqual(scene.actors[0].position, [-3, 0, 2]);
  assert.equal(scene.actors[0].source.shirt, '#2E9C9A');
  assert.equal(scene.actors[1].source.face, 'smug');
  assert.deepEqual(scene.shots.map(shot => shot.frame), [0, 96, 223]);
  assert.ok(scene.diagnostics.some(message => message.startsWith('beat.look')));
  assert.ok(scene.diagnostics.some(message => message.startsWith('shot.keep_two')));
  assert.deepEqual(toThreePosition(2, -4, 6), [1, 3, 2]);
  assert.deepEqual([legacyFrame(0.25, 10), legacyFrame(0.35, 10)], [2, 4]);
  assert.throws(() => adaptLegacyStory({title: 'x', cast: [], scenes: [{seconds: 1, cast: [{name: 'x'}]}]}), /Undeclared/);
});

test('all original story fixtures import, including non-actor camera subjects and empty dialogue', async () => {
  const root = new URL('../../skills/roblox-engine/engine/stories/', import.meta.url);
  const folders = (await readdir(root, {withFileTypes: true})).filter(entry => entry.isDirectory());
  assert.ok(folders.length >= 12);
  for (const {name} of folders) {
    const path = new URL(`${name}/story.json`, root);
    const source: unknown = JSON.parse(await readFile(path, 'utf8'));
    assert.doesNotThrow(() => adaptLegacyStory(source), name);
  }
  const dragon = JSON.parse(await readFile(new URL('dragon_in_the_park/story.json', root), 'utf8'));
  assert.ok(adaptLegacyStory(dragon).scenes[0].diagnostics.some(message => message.startsWith('shot.nonActorSubject: Dragon')));
});

test('timeline boundaries, cuts, captions and contact are frame exact', () => {
  assert.equal(demo.duration / demo.fps, 10);
  assert.equal(evaluate(demo, 82).shot.frame, 0);
  assert.equal(evaluate(demo, 83).shot.frame, 83);
  assert.equal(evaluate(demo, 123).caption, undefined);
  assert.equal(evaluate(demo, 127).holding, false);
  assert.equal(evaluate(demo, 128).holding, true);
  assert.equal(evaluate(demo, 152).face, 'joy');
  assert.throws(() => evaluate(demo, 240), /outside/);
  assert.throws(() => timelineSchema.parse({...demo, grip: 240}));
  assert.throws(() => timelineSchema.parse({...demo, sounds: [{frame: 5, cue: 'pick'}, {frame: 5, cue: 'step'}]}));
});

async function readModel(path: string) {
  const buffer = await readFile(new URL(`../public/${path}`, import.meta.url));
  assert.equal(buffer.toString('ascii', 0, 4), 'glTF');
  assert.equal(buffer.readUInt32LE(4), 2);
  assert.equal(buffer.readUInt32LE(8), buffer.length);
  const jsonEnd = 20 + buffer.readUInt32LE(12);
  const json = JSON.parse(buffer.toString('utf8', 20, jsonEnd));
  assert.ok(json.meshes.length);
  assert.ok(json.materials.length);
  for (const image of json.images ?? []) {
    assert.equal(image.uri, undefined);
    const view = json.bufferViews[image.bufferView];
    assert.ok(view.byteLength > 0);
  }

  // Node has no browser image decoder. Load the actual GLB geometry and tracks
  // without material bindings here; still renders exercise the original GLB.
  const assetInfo = {materials: json.materials.length, images: json.images?.length ?? 0};
  delete json.images;
  delete json.textures;
  delete json.materials;
  for (const mesh of json.meshes) {
    for (const primitive of mesh.primitives) delete primitive.material;
  }
  const chunk = Buffer.from(JSON.stringify(json));
  const size = Math.ceil(chunk.length / 4) * 4;
  const output = Buffer.alloc(20 + size + buffer.length - jsonEnd, 32);
  buffer.copy(output, 0, 0, 20);
  output.writeUInt32LE(output.length, 8);
  output.writeUInt32LE(size, 12);
  chunk.copy(output, 20);
  buffer.copy(output, 20 + size, jsonEnd);
  const loaded = await new GLTFLoader().parseAsync(new Uint8Array(output).buffer, '');
  return {loaded, assetInfo};
}

test('registered GLBs load with room geometry, legacy rig clips and grip', async () => {
  const room = await readModel(models.lobby.path);
  assert.ok(room.loaded.scene.getObjectByName('Countertop'));
  assert.ok(room.assetInfo.materials >= 5);
  const {loaded, assetInfo} = await readModel(models.courier.path);
  assert.equal(assetInfo.images, 3);
  assert.ok(loaded.animations.length >= 5);
  const sampler = createCharacterSampler(loaded.scene, loaded.animations);
  const at = (frame: number) => {
    const value = evaluate(demo, frame);
    return sampler.sample(value.seconds, value.face).toArray();
  };
  const grip = at(128);
  assert.notDeepEqual(at(0), at(67));
  const courier = loaded.scene.getObjectByName('Courier');
  assert.ok(courier);
  assert.ok(Math.abs(courier.position.z) < 0.001);
  assert.notDeepEqual(at(203), grip);
  at(17);
  assert.deepEqual(at(128), grip);
  assert.deepEqual(at(128), at(128));
  const visibleExpressions: string[] = [];
  loaded.scene.traverseVisible(node => {
    if (node.userData.expression) visibleExpressions.push(node.userData.expression);
  });
  assert.deepEqual(visibleExpressions, ['worry']);
});

test('production profiles use 30 fps with frame-aligned cuts, captions and grip', () => {
  const [baseline, preview, final] = renderProfiles;
  assert.equal(baseline.fps, 24);
  assert.equal(baseline.durationInFrames, 240);
  assert.deepEqual([preview.width, preview.height, final.width, final.height], [540, 960, 1080, 1920]);
  assert.equal(preview.fps, 30);
  assert.equal(final.fps, preview.fps);
  assert.equal(final.durationInFrames, 300);
  assert.deepEqual(productionDemo.shots.map(shot => shot.frame), [0, 104, 161]);
  assert.equal(evaluate(productionDemo, 159).holding, false);
  const grip = evaluate(productionDemo, 160);
  assert.equal(grip.holding, true);
  assert.equal(grip.seconds, evaluate(demo, 128).seconds);
  assert.equal(productionDemo.sounds.find(sound => sound.cue === 'pick')?.frame, 160);
  assert.equal(evaluate(productionDemo, 190).caption, evaluate(demo, 152).caption);
});
