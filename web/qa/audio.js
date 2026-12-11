// Shared Web Audio decoding, integrity and playback graph for both QA views.
export const volume = .8;
export const hashes = /^[a-f0-9]{64}$/;

export async function localResponse(path, {signal, timeout = 6000, cache = 'no-store'} = {}) {
  const deadline = AbortSignal.timeout(timeout);
  const abort = signal ? AbortSignal.any([signal, deadline]) : deadline;
  try {
    const reply = await fetch(path, {cache, signal: abort, redirect: 'error'});
    if (!reply.ok) throw new Error(`HTTP ${reply.status} for ${path}`);
    // Keep the deadline active through the body, not only the response headers.
    return await reply.arrayBuffer();
  } catch (error) {
    if (deadline.aborted && !signal?.aborted) throw new Error(`Timed out reading ${path}`);
    throw error;
  }
}

export function decoder() {
  const decoded = new Map();
  return async (context, path, hash, {stereo = false, signal} = {}) => {
    const key = `${path}:${hash}:${stereo}`;
    if (decoded.has(key)) return decoded.get(key);
    const bytes = await localResponse(path, {signal});
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const actual = Array.from(digest, b => b.toString(16).padStart(2, '0')).join('');
    if (actual !== hash) throw new Error(`Audio checksum mismatch for ${path}`);
    signal?.throwIfAborted();
    const buffer = await context.decodeAudioData(bytes);
    signal?.throwIfAborted();
    if (buffer.numberOfChannels !== (stereo ? 2 : 1)) throw new Error(`Unexpected audio channels for ${path}`);
    let mono = buffer;
    if (stereo) {
      mono = context.createBuffer(1, buffer.length, buffer.sampleRate);
      const output = mono.getChannelData(0);
      const left = buffer.getChannelData(0), right = buffer.getChannelData(1);
      for (let i = 0; i < output.length; i++) output[i] = (left[i] + right[i]) * .5;
    }
    decoded.set(key, mono);
    return mono;
  };
}

export function startAudio(context, buffer, offset, end, fade, ended) {
  const source = context.createBufferSource();
  const level = context.createGain();
  const when = context.currentTime;
  level.gain.value = volume;
  if (fade) {
    level.gain.setValueAtTime(0, when);
    level.gain.linearRampToValueAtTime(volume, when + fade);
    level.gain.setValueAtTime(volume, when + end - offset - fade);
    level.gain.linearRampToValueAtTime(0, when + end - offset);
  }
  source.buffer = buffer;
  source.connect(level);
  level.connect(context.destination);
  source.onended = () => {
    source.disconnect();
    level.disconnect();
    ended();
  };
  source.start(when, offset, end - offset);
  return source;
}
