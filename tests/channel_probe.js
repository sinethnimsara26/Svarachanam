// Instrument the real live graph, then mirror its settings in a stereo offline context.
(() => {
  const connect = AudioNode.prototype.connect;
  const start = AudioBufferSourceNode.prototype.start;
  const ramp = AudioParam.prototype.linearRampToValueAtTime;
  const paths = new WeakMap();
  const buffers = new WeakMap();
  const connections = new WeakMap();
  const ramps = new WeakMap();
  const read = Response.prototype.arrayBuffer;
  const decode = AudioContext.prototype.decodeAudioData;
  window.channelAudit = [];
  Response.prototype.arrayBuffer = async function () {
    const bytes = await read.call(this);
    paths.set(bytes, this.url);
    return bytes;
  };
  AudioContext.prototype.decodeAudioData = async function (bytes) {
    const path = paths.get(bytes);
    const buffer = await decode.call(this, bytes);
    buffers.set(buffer, path);
    return buffer;
  };
  AudioNode.prototype.connect = function (target, ...args) {
    if (this.context instanceof AudioContext) {
      const nodes = connections.get(this) ?? [];
      nodes.push(target);
      connections.set(this, nodes);
    }
    return connect.call(this, target, ...args);
  };
  AudioParam.prototype.linearRampToValueAtTime = function (value, when) {
    const count = ramps.get(this) ?? 0;
    ramps.set(this, count + 1);
    return ramp.call(this, value, when);
  };
  function statistics(render) {
    const l = render.getChannelData(0);
    const r = render.getChannelData(1);
    let lp = 0, rp = 0, dot = 0, max = 0, lPeak = 0, rPeak = 0;
    for (let i = 0; i < l.length; i++) {
      lp += l[i]**2;
      rp += r[i]**2;
      dot += l[i]*r[i];
      max = Math.max(max, Math.abs(l[i]-r[i]));
      lPeak = Math.max(lPeak, Math.abs(l[i]));
      rPeak = Math.max(rPeak, Math.abs(r[i]));
    }
    return {leftRms: Math.sqrt(lp/l.length), rightRms: Math.sqrt(rp/l.length),
      leftPeak: lPeak, rightPeak: rPeak, maxDifference: max,
      correlation: lp && rp ? dot/Math.sqrt(lp*rp) : null};
  }
  async function mirror(buffer, offset, length, gain, fades, settings, control) {
    const ctx = new OfflineAudioContext(2, Math.ceil(length*buffer.sampleRate)+1, buffer.sampleRate);
    const source = ctx.createBufferSource();
    const level = ctx.createGain();
    Object.assign(level, settings);
    source.buffer = buffer;
    level.gain.value = gain;
    if (fades) {
      const fade = Math.min(.002, length/2);
      level.gain.setValueAtTime(0, 0);
      level.gain.linearRampToValueAtTime(gain, fade);
      level.gain.setValueAtTime(gain, length-fade);
      level.gain.linearRampToValueAtTime(0, length);
    }
    source.connect(level);
    if (control) {
      const merger = ctx.createChannelMerger(2);
      level.connect(merger, 0, 0);
      if (control === "unequal") {
        const reduce = ctx.createGain();
        reduce.gain.value = .5;
        level.connect(reduce);
        reduce.connect(merger, 0, 1);
      }
      merger.connect(ctx.destination);
    } else {
      level.connect(ctx.destination);
    }
    source.start(0, offset, length);
    return statistics(await ctx.startRendering());
  }
  window.channelControls = async () => {
    const ctx = new OfflineAudioContext(2, 4096, 44100);
    const buffer = ctx.createBuffer(1, 4096, 44100);
    buffer.getChannelData(0).set(Float32Array.from({length:4096}, (_,i) => .1*Math.sin(i*.07)));
    const render = control => mirror(buffer, 0, buffer.duration, .8, false, {}, control);
    return Promise.all([render(), render("left"), render("unequal")]);
  };
  AudioBufferSourceNode.prototype.start = function (when, offset, length) {
    if (this.context instanceof AudioContext) {
      const [level, ...extra] = connections.get(this) ?? [];
      const ctx = this.context;
      const buffer = this.buffer;
      const target = connections.get(level) ?? [];
      const settings = {channelCount:level.channelCount, channelCountMode:level.channelCountMode,
        channelInterpretation:level.channelInterpretation};
      const fades = ramps.get(level.gain) ?? 0;
      const item = {path:buffers.get(buffer), channels: buffer.numberOfChannels,
        rate:buffer.sampleRate, frames:buffer.length, destination:ctx.destination.channelCount,
        maxDestination:ctx.destination.maxChannelCount, destinationMode:ctx.destination.channelCountMode,
        destinationInterpretation:ctx.destination.channelInterpretation,
        settings, gain:level.gain.value, offset, length, fades,
        straight:!extra.length && target.length===1 && target[0]===ctx.destination};
      window.channelAudit.push(item);
      mirror(buffer, offset, length, item.gain, fades, settings).then(stats => { item.stereo=stats; });
    }
    return start.call(this, when, offset, length);
  };
})();
