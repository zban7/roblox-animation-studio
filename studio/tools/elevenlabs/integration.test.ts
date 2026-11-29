import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtemp, readFile, readdir, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import {compileAudioPlan} from '../../src/audio-plan.ts';
import {requestSchema} from './contracts.ts';
import {estimate, prepareRequest, runJob, stageAudio} from './jobs.ts';
import {createProvider, ProviderError, safeApi} from './provider.ts';

const voices = {lead: {voiceId: 'test_lead'}, partner: {voiceId: 'test_partner'}};
const pricing = {reference: 'fixture', creditsPerUnit: 1};

test('ElevenLabs SDK contract, cost guard, persistent cache, FFmpeg and frame sync', async () => {
  const root = await mkdtemp(join(tmpdir(), 'ras-voice-'));
  try {
    const input = join(root, 'fixture.wav');
    const mp3 = join(root, 'fixture.mp3');
    execFileSync(process.env.FFMPEG ?? 'ffmpeg',
      ['-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=1', input]);
    execFileSync(process.env.FFMPEG ?? 'ffmpeg', ['-v', 'error', '-i', input, mp3]);
    const sample = await readFile(mp3);
    const chars = [...'Ja. Gut!'];
    const alignment = {characters: chars, character_start_times_seconds: chars.map((_, i) => i / 10),
      character_end_times_seconds: chars.map((_, i) => (i + 1) / 10)};
    const seen: string[] = [];
    const client = createProvider('fixture-key', {fetch: async (resource, init) => {
      const request = new globalThis.Request(resource, init);
      assert.equal(request.headers.get('xi-api-key'), 'fixture-key');
      const url = new URL(request.url);
      assert.equal(url.hostname, 'api.elevenlabs.io');
      seen.push(url.pathname);
      const headers = {'request-id': 'fixture-request', 'x-character-count': '8'};
      if (url.pathname === '/v1/speech-to-text') {
        const body = await request.formData();
        assert.equal(body.get('model_id'), 'scribe_v2');
        assert.equal(body.get('timestamps_granularity'), 'word');
        assert.ok(body.get('file') instanceof File);
        return Response.json({text: 'Ja.', language_code: 'deu', language_probability: 1,
          words: [{text: 'Ja.', type: 'word', start: 0.1, end: 0.4, speaker_id: 'speaker_0', logprob: 0}]}, {headers});
      }
      if (url.pathname === '/v1/sound-generation') {
        assert.equal((await request.json()).duration_seconds, 1);
        return new Response(new Uint8Array(sample), {headers: {...headers, 'content-type': 'audio/mpeg'}});
      }
      const body = await request.json();
      assert.equal(url.searchParams.get('output_format'), 'mp3_44100_128');
      const data = {audio_base64: sample.toString('base64'), alignment};
      if (url.pathname === '/v1/text-to-dialogue/with-timestamps') {
        assert.equal(body.language_code, 'de');
        assert.equal(body.inputs[1].voice_id, 'test_partner');
        return Response.json({...data, voice_segments: [
          {voice_id: 'test_lead', start_time_seconds: 0, end_time_seconds: 0.4,
            character_start_index: 0, character_end_index: 4, dialogue_input_index: 0},
          {voice_id: 'test_partner', start_time_seconds: 0.4, end_time_seconds: 1,
            character_start_index: 4, character_end_index: 8, dialogue_input_index: 1},
        ]}, {headers});
      }
      assert.equal(url.pathname, '/v1/text-to-speech/test_lead/with-timestamps');
      assert.equal(body.model_id, 'eleven_multilingual_v2');
      return Response.json(data, {headers});
    }});
    const cache = join(root, 'cache');
    const prepare = (job: unknown) => prepareRequest(requestSchema.parse({voices, job, pricing}), root);
    const speech = await prepare({kind: 'speech', profile: 'lead', text: 'Ja. Gut!'});
    assert.equal((await estimate(cache, speech)).estimatedCredits, 8);
    await assert.rejects(runJob(cache, speech, 7, () => client), /excede/);
    assert.equal(seen.length, 0);
    const result = await runJob(cache, speech, 8, () => client);
    assert.equal(result.requestId, 'fixture-request');
    assert.equal((await runJob(cache, speech, 0, () => {throw Error('API called after cache hit');})).cacheHit, true);
    const dialogue = await prepare({kind: 'dialogue', lines: [
      {speaker: 'Courier', profile: 'lead', text: 'Ja.'}, {speaker: 'Driver', profile: 'partner', text: 'Gut!'},
    ]});
    await runJob(cache, dialogue, 8, () => client);
    const props = await stageAudio(cache, dialogue.key, root);
    props.clips[0].from = 3;
    props.clips[0].anchors = [{id: 'pickup', word: 1}];
    const [clip] = compileAudioPlan(props, 30);
    assert.deepEqual(clip.phrases.map(phrase => phrase.speaker), ['Courier', 'Driver']);
    assert.deepEqual(clip.actions, [{id: 'pickup', frame: 15}]);
    assert.ok((await readdir(join(root, 'generated'))).includes(`${dialogue.key}.wav`));

    await runJob(cache, await prepare({kind: 'sfx', text: 'Quiet latch', seconds: 1}), 1, () => client);
    const stt = await prepare({kind: 'transcription', file: input, language: 'deu'});
    await runJob(cache, stt, 1, () => client);
    const transcript = JSON.parse(await readFile(join(cache, stt.key, 'result.json'), 'utf8'));
    assert.equal(transcript.words[0].speaker, 'speaker_0');
    assert.equal(transcript.transcript.language, 'deu');
    assert.equal(seen.length, 4);
    const ledger = await readFile(join(cache, 'usage.jsonl'), 'utf8');
    assert.equal(ledger.match(/"status":"complete"/g)?.length, 4);
    assert.ok(!ledger.includes('fixture-key') && !ledger.includes('Quiet latch'));
  } finally {
    await rm(root, {recursive: true, force: true});
  }
});

test('429 and uncertain billing use zero retries and reject duplicate spend', async () => {
  const root = await mkdtemp(join(tmpdir(), 'ras-credits-'));
  try {
    const job = await prepareRequest(requestSchema.parse({
      job: {kind: 'sfx', text: 'Quiet latch', seconds: 1}, pricing,
    }), root);
    let calls = 0;
    const limited = createProvider('fixture-key', {fetch: async () => {
      calls++;
      return Response.json({detail: 'sensitive provider message'}, {status: 429});
    }});
    await assert.rejects(runJob(root, job, 1, () => limited), /HTTP 429/);
    assert.equal(calls, 1);
    const uncertain = createProvider('fixture-key', {
      timeoutSeconds: 1,
      fetch: async () => { calls++; throw new Error('private error'); },
    });
    await assert.rejects(runJob(root, job, 1, () => uncertain), /Reconcilie/);
    await assert.rejects(runJob(root, job, 1, () => uncertain), /pendente de conciliação/);
    assert.equal(calls, 2);
    const ledger = await readFile(join(root, 'usage.jsonl'), 'utf8');
    assert.match(ledger, /"status":"rejected"/);
    assert.match(ledger, /"status":"reconcile"/);
    assert.doesNotMatch(ledger, /private error|sensitive provider message/);
  } finally {
    await rm(root, {recursive: true, force: true});
  }
});

test('read-only SDK authentication failure reports the key ID issue without exposing the response', async () => {
  const client = createProvider('fixture-key', {fetch: async (resource, init) => {
    const request = new globalThis.Request(resource, init);
    assert.equal(request.method, 'GET');
    assert.equal(request.redirect, 'error');
    assert.equal(request.headers.get('xi-api-key'), 'fixture-key');
    return Response.json({
      detail: {status: 'api_key_id_used_as_api_key', message: 'private provider response'},
    }, {status: 400});
  }});
  await assert.rejects(safeApi(() => client.user.subscription.get()), (error: unknown) => {
    assert.ok(error instanceof ProviderError);
    assert.equal(error.status, 400);
    assert.match(error.message, /recebeu o ID da chave/);
    assert.doesNotMatch(error.message, /fixture-key|private provider response/);
    return true;
  });
});
