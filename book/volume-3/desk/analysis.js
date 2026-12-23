"use strict";

const Meter = (() => {
  // ANCHOR: display
  function envelope(samples, bins) {
    const length = samples.length;
    if (!Number.isInteger(bins) || bins < 1 || bins > length) throw new Error("column count");
    return Array.from({length:bins}, (_,i) => {
      const a = Math.floor(i*length/bins);
      const b = Math.floor((i+1)*length/bins);
      let low = Infinity, high = -Infinity;
      for (let j=a; j<b; j++) {
        low = Math.min(low,samples[j]);
        high = Math.max(high,samples[j]);
      }
      return [low, high];
    });
  }
  // Radix two, decimation in time. Single-sided peak amplitude, relative to 1 FS.
  function spectrum(samples) {
    const n = samples.length;
    if (n < 4 || n > 4096 || (n & (n-1))) throw new Error("FFT length");
    const re = new Float64Array(n), im = new Float64Array(n);
    for (let j=0, i=0; i<n; i++) {
      re[j] = samples[i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / n));
      let mask = n >> 1;
      while (mask && (mask & j)) { j ^= mask; mask >>= 1; }
      j ^= mask;
    }
    for (let width=2; width<=n; width*=2) {
      const half = width/2;
      for (let base=0; base<n; base+=width) {
        for (let j=0; j<half; j++) {
          const phase = -2 * Math.PI * j/width;
          const c = Math.cos(phase), s = Math.sin(phase);
          const a = j+base, b = a+half;
          const x = c*re[b] - s*im[b], y = s*re[b] + c*im[b];
          re[b] = re[a]-x; im[b] = im[a]-y;
          re[a] += x; im[a] += y;
        }
      }
    }
    return Array.from({length:n/2+1},(_,i) =>
      Math.hypot(re[i],im[i]) * (i === 0 || i === n/2 ? 2 : 4) / n);
  }
  // Frequency response of a finite mono record at a single angular frequency.
  function response(x, omega) {
    let real = 0, imag = 0;
    x.forEach((v, i) => { real += v*Math.cos(i*omega); imag -= v*Math.sin(i*omega); });
    return {amplitude:Math.hypot(real,imag), phase:Math.atan2(imag,real)};
  }
  function ramp(from, to, n) {
    if (!Number.isInteger(n) || n < 1 || n > 128) throw new Error("ramp length");
    return Array.from({length:n}, (_,i) => from + (to-from)*((i+1)/n));
  }
  // ANCHOR_END: display

  // ANCHOR: request
  // Policy double with no privileged operations. The actual Tauri ACL is separate.
  function control(editor, grant) {
    return async (caller, text) => {
      if (caller !== grant) throw new Error("caller denied");
      if (typeof text !== "string" || text.length > 64 ||
        !/^\["(hz|level)",[0-9]{1,4},[0-9]{1,6}\]$/.test(text))
        throw new Error("invalid request");
      const [op, value, revision] = JSON.parse(text);
      return editor.commit(op,value,undefined,revision).revision;
    };
  }
  // ANCHOR_END: request

  // ANCHOR: generation
  // Offline control lab. No threads, audio calls, retirement or real-time claims.
  function boundary() {
    let serial=0, desired=0, waiting=null, current=null, last=0;
    const token = () => {
      if (serial >= 999999) throw new Error("restart lab");
      return ++serial;
    };
    return {
      request() { waiting = null; return desired = token(); },
      finish(job, valid) {
        if (!desired || desired !== job) return false;
        desired = 0;
        waiting = valid ? job : null;
        return valid;
      },
      install() {
        if (!waiting) return false;
        current = waiting;
        waiting = null;
        last = 0;
        return true;
      },
      write(generation, sequence) {
        if (!current || current !== generation ||
            !Number.isSafeInteger(sequence) || sequence <= last) return false;
        last = sequence;
        return true;
      },
      active() { return current; }
    };
  }
  function pulls() {
    let binding, pending, latest, count = 0;
    function matches(a,b) {
      return ["epoch","generation","node","port","rate"].every(key => a[key] === b[key]);
    }
    return {
      // Each new object identifies one subscription, even on a return to the same port.
      bind({epoch,generation,node,port,rate}) {
        binding = {epoch,generation,node,port,rate};
        latest = null; // charge the outstanding pull until acknowledgement
      },
      push(b, samples, stamp) {
        if (!matches(b,binding) || !Number.isFinite(stamp) || !(samples instanceof Float32Array) ||
          samples.length !== 256 || samples.buffer.byteLength !== 1024) return false;
        latest = {binding, samples:samples.slice(), stamp};
        return true;
      },
      pull() {
        if (pending || !latest || count >= 999999) return null;
        const {binding:source,samples,stamp} = latest;
        pending = {binding:source, stamp, id:++count};
        latest = null;
        return {...source, samples, stamp, id:pending.id};
      },
      accept(id, now) {
        if (!pending || pending.id !== id) return false;
        const item = pending;
        pending = null;
        const age = now - item.stamp;
        return item.binding === binding && age >= 0 && age <= 100;
      }
    };
  }
  // ANCHOR_END: generation
  return {envelope, spectrum, response, ramp, control, boundary, pulls};
})();
if (typeof module !== "undefined") module.exports = Meter;
