/* Companion-free identification (spec 273): streaming SHA-256 and the\n   companion's content-signature family detection, mirrored in the browser\n   so an upload can be identified where the File already is. */
(function () {
  'use strict';
  var root = typeof window !== 'undefined' ? window : globalThis;
  var MAX_BYTES = 200000000;
  var SLICE = 1024 * 1024;

  /* --- Streaming SHA-256 (FIPS 180-4) over Blob slices --- */
  var K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];
  function rotr(x, n) { return (x >>> n) | (x << (32 - n)); }
  function createHasher() {
    var h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
             0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var block = new Uint8Array(64);
    var blockLen = 0;
    var total = 0;
    function compress(buf, off) {
      var w = new Array(64);
      var i;
      for (i = 0; i < 16; i++) {
        w[i] = (buf[off + i * 4] << 24) | (buf[off + i * 4 + 1] << 16) |
               (buf[off + i * 4 + 2] << 8) | buf[off + i * 4 + 3];
      }
      for (i = 16; i < 64; i++) {
        var s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        var s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
      }
      var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (i = 0; i < 64; i++) {
        var s1b = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        var ch = (e & f) ^ (~e & g);
        var t1 = (hh + s1b + ch + K[i] + w[i]) | 0;
        var s0b = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        var maj = (a & b) ^ (a & c) ^ (b & c);
        var t2 = (s0b + maj) | 0;
        hh = g; g = f; f = e; e = (d + t1) | 0;
        d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + b) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
      h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + hh) | 0;
    }
    return {
      update: function (chunk) {
        total += chunk.length;
        var off = 0;
        while (off < chunk.length) {
          var take = Math.min(64 - blockLen, chunk.length - off);
          block.set(chunk.subarray(off, off + take), blockLen);
          blockLen += take;
          off += take;
          if (blockLen === 64) { compress(block, 0); blockLen = 0; }
        }
      },
      digestHex: function () {
        var bitLenHi = Math.floor(total / 536870912);
        var bitLenLo = (total * 8) >>> 0;
        var pad = new Uint8Array(72);
        pad[0] = 0x80;
        var padLen = blockLen < 56 ? 56 - blockLen : 120 - blockLen;
        var tail = new Uint8Array(padLen + 8);
        tail.set(pad.subarray(0, padLen), 0);
        var dv = new DataView(tail.buffer);
        dv.setUint32(padLen, bitLenHi);
        dv.setUint32(padLen + 4, bitLenLo);
        this.update(tail);
        /* update() advanced total, but the hashed bytes are the padding over\n           the original message; digest is read from h either way. */
        return h.map(function (word) {
          return ('0000000' + (word >>> 0).toString(16)).slice(-8);
        }).join('');
      }
    };
  }
  function checkCancelled(isCancelled) {
    if (isCancelled && isCancelled()) {
      var err = new Error('Cancelled.');
      err.cancelled = true;
      throw err;
    }
  }
  async function hashBlob(blob, isCancelled) {
    var hasher = createHasher();
    var offset = 0;
    while (offset < blob.size) {
      checkCancelled(isCancelled);
      var end = Math.min(offset + SLICE, blob.size);
      hasher.update(new Uint8Array(await blob.slice(offset, end).arrayBuffer()));
      offset = end;
    }
    return hasher.digestHex();
  }

  /* --- Signature helpers (mirror detect_family's head/tail reads) --- */
  function ascii(bytes, from, to) {
    var out = '';
    for (var i = from; i < to && i < bytes.length; i++) out += String.fromCharCode(bytes[i]);
    return out;
  }
  function hasPrefix(bytes, prefix) {
    if (bytes.length < prefix.length) return false;
    for (var i = 0; i < prefix.length; i++) if (bytes[i] !== prefix[i]) return false;
    return true;
  }
  function findBytes(haystack, needle) {
    if (!needle.length) return true;
    outer: for (var i = 0; i + needle.length <= haystack.length; i++) {
      for (var j = 0; j < needle.length; j++) {
        if (haystack[i + j] !== needle[j]) continue outer;
      }
      return true;
    }
    return false;
  }
  function findLast(haystack, needle, fromEnd) {
    for (var i = haystack.length - needle.length; i >= 0; i--) {
      var ok = true;
      for (var j = 0; j < needle.length; j++) {
        if (haystack[i + j] !== needle[j]) { ok = false; break; }
      }
      if (ok) return i;
    }
    return -1;
  }
  function u16le(bytes, off) { return bytes[off] | (bytes[off + 1] << 8); }
  function u32le(bytes, off) {
    return (bytes[off] | (bytes[off + 1] << 8) | (bytes[off + 2] << 16) | (bytes[off + 3] << 24)) >>> 0;
  }
  function trimmedEnd(bytes) {
    var end = bytes.length;
    while (end > 0) {
      var b = bytes[end - 1];
      if (b === 0x20 || b === 0x09 || b === 0x0a || b === 0x0d || b === 0x0c || b === 0x0b) end--;
      else break;
    }
    return end;
  }
  function latin1(bytes) {
    var out = '';
    for (var i = 0; i < bytes.length; i += 8192) {
      out += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
    }
    return out;
  }

  /* --- Container checks that need more than head/tail --- */
  async function inflateEntry(file, entry) {
    var header = new Uint8Array(await file.slice(entry.localOffset, entry.localOffset + 30).arrayBuffer());
    if (header.length < 30 || !hasPrefix(header, [0x50, 0x4b, 0x03, 0x04])) return null;
    var start = entry.localOffset + 30 + u16le(header, 26) + u16le(header, 28);
    var compressed = new Uint8Array(await file.slice(start, start + entry.compressedSize).arrayBuffer());
    if (entry.method === 0) return compressed;
    if (entry.method !== 8 || typeof DecompressionStream === 'undefined') return null;
    try {
      var stream = new Blob([compressed]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
      return new Uint8Array(await new Response(stream).arrayBuffer());
    } catch (problem) {
      return null;
    }
  }
  async function slidesZipFamily(file) {
    var windowSize = Math.min(file.size, 70000);
    var tail = new Uint8Array(await file.slice(file.size - windowSize).arrayBuffer());
    var eocd = findLast(tail, [0x50, 0x4b, 0x05, 0x06]);
    if (eocd < 0 || tail.length - eocd < 22) return null;
    var cdSize = u32le(tail, eocd + 12);
    var cdOffset = u32le(tail, eocd + 16);
    if (!cdSize || cdSize > 33554432 || cdOffset + cdSize > file.size) return null;
    var cd = new Uint8Array(await file.slice(cdOffset, cdOffset + cdSize).arrayBuffer());
    var wanted = {};
    var off = 0;
    while (off + 46 <= cd.length && hasPrefix(cd.subarray(off), [0x50, 0x4b, 0x01, 0x02])) {
      var nameLen = u16le(cd, off + 28);
      var name = ascii(cd, off + 46, off + 46 + nameLen);
      if (name === '[Content_Types].xml' || name === 'ppt/presentation.xml') {
        wanted[name] = {
          method: u16le(cd, off + 10), compressedSize: u32le(cd, off + 20),
          size: u32le(cd, off + 24), localOffset: u32le(cd, off + 42)
        };
      }
      off += 46 + nameLen + u16le(cd, off + 30) + u16le(cd, off + 32);
    }
    var types = wanted['[Content_Types].xml'];
    var presentation = wanted['ppt/presentation.xml'];
    if (!types || !presentation || types.size > 2000000 || presentation.size > 2000000) return null;
    var typesBytes = await inflateEntry(file, types);
    var presentationBytes = await inflateEntry(file, presentation);
    if (!typesBytes || !presentationBytes) return null;
    if (latin1(typesBytes).indexOf('presentationml.presentation.main+xml') < 0) return null;
    if (!/<(?:[A-Za-z_][\w.-]*:)?presentation(?=[\s/>])/.test(latin1(presentationBytes.subarray(0, 4096)))) return null;
    return 'slides';
  }
  async function scanOleSlides(file, isCancelled) {
    var markerText = 'PowerPoint Document';
    var marker = new Uint8Array(markerText.length * 2);
    for (var i = 0; i < markerText.length; i++) {
      marker[i * 2] = markerText.charCodeAt(i);
      marker[i * 2 + 1] = 0;
    }
    var overlap = new Uint8Array(0);
    var offset = 0;
    while (offset < file.size) {
      checkCancelled(isCancelled);
      var end = Math.min(offset + SLICE, file.size);
      var chunk = new Uint8Array(await file.slice(offset, end).arrayBuffer());
      var joined = new Uint8Array(overlap.length + chunk.length);
      joined.set(overlap, 0);
      joined.set(chunk, overlap.length);
      if (findBytes(joined, marker)) return true;
      overlap = joined.slice(Math.max(0, joined.length - (marker.length - 1)));
      offset = end;
    }
    return false;
  }

  /* --- detect_family port: same order, same signature table --- */
  async function detectFamily(head, tail, file, isCancelled) {
    var size = file.size;
    var tailEnd = trimmedEnd(tail);
    if (hasPrefix(head, [0x25, 0x50, 0x44, 0x46, 0x2d]) && findBytes(tail, [0x25, 0x25, 0x45, 0x4f, 0x46])) return 'pdf';
    if (hasPrefix(head, [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]) && findBytes(tail, [0x49, 0x45, 0x4e, 0x44])) return 'image';
    if (hasPrefix(head, [0xff, 0xd8, 0xff]) && tailEnd >= 2 && tail[tailEnd - 2] === 0xff && tail[tailEnd - 1] === 0xd9) return 'image';
    if ((ascii(head, 0, 6) === 'GIF87a' || ascii(head, 0, 6) === 'GIF89a') && tailEnd > 0 && tail[tailEnd - 1] === 0x3b) return 'image';
    if (ascii(head, 0, 4) === 'RIFF' && ascii(head, 8, 12) === 'WEBP' && head.length >= 8 && u32le(head, 4) + 8 <= size) return 'image';
    if (ascii(head, 0, 2) === 'BM' && head.length >= 6 && u32le(head, 2) === size) return 'image';
    if (hasPrefix(head, [0x49, 0x49, 0x2a, 0x00]) || hasPrefix(head, [0x4d, 0x4d, 0x00, 0x2a])) return 'image';
    if (ascii(head, 0, 3) === 'ID3' || (head.length > 2 && head[0] === 0xff && (head[1] & 0xe0) === 0xe0)) return 'audio';
    if (ascii(head, 0, 4) === 'fLaC') return 'audio';
    if (ascii(head, 0, 4) === 'OggS') return findBytes(head, [0x74, 0x68, 0x65, 0x6f, 0x72, 0x61]) ? 'video' : 'audio';
    if (ascii(head, 0, 4) === 'RIFF' && ascii(head, 8, 12) === 'WAVE') return 'audio';
    if (ascii(head, 0, 4) === 'RIFF' && ascii(head, 8, 12) === 'AVI ') return 'video';
    if (hasPrefix(head, [0x1a, 0x45, 0xdf, 0xa3])) return 'video';
    if (ascii(head, 4, 8) === 'ftyp') {
      var brand = ascii(head, 8, 12);
      if (['avif', 'avis', 'heic', 'heix', 'hevc', 'hevx', 'mif1', 'msf1'].indexOf(brand) >= 0) return 'image';
      return findBytes(head.subarray(8, 24), [0x4d, 0x34, 0x41]) ? 'audio' : 'video';
    }
    if (hasPrefix(head, [0x00, 0x00, 0x01, 0xba]) || hasPrefix(head, [0x00, 0x00, 0x01, 0xb3])) return 'video';
    if (hasPrefix(head, [0x50, 0x4b, 0x03, 0x04])) {
      var slides = await slidesZipFamily(file);
      if (slides) return slides;
    }
    if (hasPrefix(head, [0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1])) {
      if (await scanOleSlides(file, isCancelled)) return 'slides';
    }
    return null;
  }

  async function identify(file, isCancelled) {
    if (!file || !file.name || file.name === '.' || file.name === '..' ||
        file.name.indexOf('/') >= 0 || file.name.indexOf('\\') >= 0) {
      throw new Error('A plain filename is required.');
    }
    if (file.name.length > 255) throw new Error('The filename is too long.');
    if (!(file.size > 0) || file.size > MAX_BYTES) {
      throw new Error('A file must be between 1 byte and 200 MB.');
    }
    var head = new Uint8Array(await file.slice(0, 256).arrayBuffer());
    var tail = new Uint8Array(await file.slice(Math.max(0, file.size - 4096)).arrayBuffer());
    var family = await detectFamily(head, tail, file, isCancelled);
    if (!family) throw new Error('This file type is not supported or the file is malformed.');
    var sha256 = await hashBlob(file, isCancelled);
    return { sha256: sha256, family: family, size: file.size, name: file.name };
  }

  root.gkpsMediaIdentify = { identify: identify, detectFamily: detectFamily, hashBlob: hashBlob };
})();
