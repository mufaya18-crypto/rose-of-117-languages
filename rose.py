"""3D Rose sculpted from 22,186 'I love you' phrases across 117 languages.

Run:
    python rose.py

Generates index.html and opens it in your default browser.
"""

from __future__ import annotations

import json
import tempfile
import webbrowser
from pathlib import Path

# Exactly 117 expressions of "I love you" across languages and dialects
PHRASES_117: list[str] = [
    "I love you", "Я тебя люблю", "Te amo", "Je t'aime", "Ich liebe dich",
    "Ti amo", "Eu te amo", "사랑해", "愛してる", "我爱你",
    "Seni seviyorum", "أحبك", "मैं तुमसे प्यार करता हूँ", "Мен сені сүйемін",
    "Men seni sevaman", "Я люблю тебе", "Kocham cię", "Miluji tě",
    "Σ' αγαπώ", "Anh yêu em", "ฉันรักคุณ", "Saya cinta kamu", "Mahal kita",
    "Nakupenda", "Ngiyakuthanda", "Ke a go rata", "Rohechu",
    "Ina son ki", "A huru m gi n'anya", "Mɛlɛ wɛ", "Wo dɔ me", "Ndinokuda",
    "Ndagukunda", "Ek is lief vir jou", "Ke a o rata", "Wa ku rhandza",
    "Ndinokuda kwazvo", "Je t'aime bien", "Volim te", "Të dua", "Të duash",
    "Më pëlqen", "Aloha au ia 'oe", "Kia aroha", "Aroha nui", "Ayóó'ánííshní",
    "Ni minna", "Wela'lin", "Qasagin", "Quyanaqpak", "Ananaq",
    "Miamii", "Ta gaol agam ort", "Tha gaol agam ort", "Rwy'n dy garu di",
    "Is breá liom thú", "Maite zaitut", "T'estimo", "Eu quérote",
    "Te quiero mucho", "Mi amas vin", "Mi amas", "Kimi ga suki da",
    "Suki da yo", "Wo ai ni", "Wo xi huan ni", "Wǒ ài nǐ",
    "Luv ya", "I luv u", "Love u", "Te estimo molt", "T'amo tanto",
    "Je t'adore", "Ich hab dich lieb", "Ik hou van jou", "Ek het jou lief",
    "Jag älskar dig", "Jeg elsker deg", "Jeg elsker dig nu", "Ég elska þig",
    "Rakastan sinua", "Ma armastan sind", "Es tevi mīlu", "Aš tave myliu",
    "Szeretlek", "Te iubesc", "Обичам те", "Те сакам", "Волим те",
    "Љубав моја", "Я кахаю цябе", "Люблю тебе щиро", "Mən səni sevirəm",
    "Սիրում եմ քեզ", "მიყვარხარ", "אני אוהב אותך", "אני אוהבת אותך",
    "دوستت دارم", "دوستت دارم عزیزم", "میں تم سے پیار کرتا ہوں", "ਮੈਂ ਤੈਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ",
    "હું તને પ્રેમ કરું છું", "நான் உன்னை காதலிக்கிறேன்", "నేను నిన్ను ప్రేమిస్తున్నాను",
    "ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ", "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു", "මම ඔයාට ආදරෙයි",
    "আমি তোমাকে ভালোবাসি", "म तिमीलाई माया गर्छु", "ငါမင်းကိုချစ်တယ်",
    "ខ្ញុំស្រឡាញ់អ្នក", "ຂ້ອຍຮັກເຈົ້າ", "Mba'eichapaite", "Kuyayki",
    "Rohayhu", "Gihigugma tika", "Me te aroha",
]

HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Rose of 22,186 Confessions · 117 Languages</title>
  <style>
    :root {
      --bg: #070309;
      --panel: rgba(16, 8, 22, 0.72);
      --border: rgba(255, 210, 228, 0.14);
      --text: #f7e8ef;
      --muted: rgba(247, 232, 239, 0.62);
      --accent: #f26b92;
      --leaf: #6fd3a0;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: radial-gradient(circle at 50% 42%, #1a091e 0%, var(--bg) 72%);
      color: var(--text);
      font-family: Georgia, "Times New Roman", serif;
    }
    canvas#glc, canvas#fx {
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
    }
    canvas#fx {
      cursor: pointer;
    }
    .hud {
      position: fixed;
      left: 20px;
      right: 20px;
      bottom: 18px;
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      pointer-events: none;
      z-index: 10;
    }
    .stats {
      background: var(--panel);
      border: 1px solid var(--border);
      backdrop-filter: blur(10px);
      border-radius: 12px;
      padding: 12px 16px;
      min-width: 240px;
    }
    .stats-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 14px;
      font-size: 13px;
      color: var(--muted);
    }
    .stats-row strong {
      font-size: 20px;
      font-weight: 600;
      color: var(--text);
      letter-spacing: 0.02em;
    }
    .progress-track {
      margin-top: 8px;
      height: 3px;
      width: 100%;
      background: rgba(255, 255, 255, 0.1);
      border-radius: 999px;
      overflow: hidden;
    }
    #line {
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, var(--accent), #ffc2d4);
      transition: width 60ms linear;
    }
    #time {
      margin-top: 8px;
      display: flex;
      gap: 10px;
      font-size: 11px;
      color: var(--muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }
    #time span.on {
      color: #ff9cb8;
    }
    .code-box {
      background: var(--panel);
      border: 1px solid var(--border);
      backdrop-filter: blur(10px);
      border-radius: 12px;
      padding: 10px 14px;
      max-width: 340px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 11px;
      line-height: 1.45;
      color: rgba(247, 232, 239, 0.78);
    }
    .code-box em {
      font-style: normal;
      color: var(--muted);
      margin-right: 8px;
    }
    .code-box u {
      text-decoration: none;
      color: var(--leaf);
    }
    @media (max-width: 720px) {
      .code-box { display: none; }
    }
  </style>
</head>
<body>
  <canvas id="glc"></canvas>
  <canvas id="fx"></canvas>

  <div class="hud">
    <div class="stats">
      <div class="stats-row">
        <span>Phrases in bloom</span>
        <strong id="n">0</strong>
      </div>
      <div class="stats-row" style="margin-top: 4px;">
        <span>117 languages · Click canvas to pause</span>
        <span id="clock">00:00</span>
      </div>
      <div class="progress-track"><div id="line"></div></div>
      <div id="time">
        <span>00s Bud</span>
        <span>03.5s Unfold</span>
        <span>06s Bloom</span>
        <span>22s Epilogue</span>
      </div>
    </div>

    <div class="code-box"><pre id="pre"></pre></div>
  </div>

  <script>
    const P = __PHRASES_JSON__;
    const TOTAL = 22186;
    const TOTAL4 = TOTAL * 4;
    const DURATION = 28.0;
    const $ = id => document.getElementById(id);

    const glc = $("glc");
    const fx = $("fx");
    const g2 = fx.getContext("2d");
    const gl = glc.getContext("webgl2", { antialias: true, alpha: true });
    if (!gl) {
      document.body.innerHTML = "<p style='padding:24px;color:#fff'>WebGL 2 is required to view this 3D rose.</p>";
      throw new Error("WebGL 2 unavailable");
    }

    // ---------- Phrase texture atlas (117 languages) ----------
    const atlas = document.createElement("canvas");
    atlas.width = 2048;
    atlas.height = 1920;
    const a2 = atlas.getContext("2d");
    a2.fillStyle = "#ffffff";
    a2.textBaseline = "middle";
    a2.font = "600 40px Georgia, 'Times New Roman', serif";

    const widths = P.map((s, i) => {
      const x = (i % 4) * 512;
      const y = Math.floor(i / 4) * 64;
      a2.fillText(s, x + 6, y + 32, 496);
      return Math.min(a2.measureText(s).width + 12, 508);
    });

    // ---------- 22,186 botanical instances ----------
    let seed = 2026;
    const rnd = () => {
      seed = (seed * 16807) % 2147483647;
      return (seed - 1) / 2147483646;
    };

    const A = new Float32Array(TOTAL4);
    const B = new Float32Array(TOTAL4);
    const PETALS = 24;

    for (let k = 0; k < TOTAL; k++) {
      const q = rnd();
      let type = 0;
      let id = 0;
      let u = rnd();
      let v = rnd() * 2.0 - 1.0;

      if (q < 0.90) {
        type = 0; // petal
        id = Math.floor(Math.pow(rnd(), 0.72) * PETALS);
        u = Math.pow(u, 0.62);
        const e = rnd();
        if (e < 0.14) u = 1.0 - rnd() * 0.015; // delicate petal margin
        else if (e < 0.18) v = (rnd() < 0.5 ? -1.0 : 1.0) * (1.0 - rnd() * 0.02);
      } else if (q < 0.935) {
        type = 1; // stem
      } else if (q < 0.975) {
        type = 2; // leaves
        id = Math.floor(rnd() * 3);
        if (rnd() < 0.3) v = v < 0.0 ? -1.0 : 1.0;
      } else {
        type = 3; // sepals
        id = Math.floor(rnd() * 5);
      }

      const p = k % P.length;
      const k4 = k * 4;
      A.set([type, id, u, v], k4);
      B.set([
        ((p % 4) * 512) / 2048,
        (Math.floor(p / 4) * 64) / 1920,
        widths[p] / 2048,
        rnd(),
      ], k4);
    }

    // ---------- Shaders ----------
    const VS = `#version 300 es
    in vec4 a;
    in vec4 b;
    uniform mat4 VP;
    uniform float open, glitch, time;
    uniform mediump float soft;
    out vec2 uv;
    out vec4 col;

    float hash(float n) {
      return fract(sin(n) * 43758.5453123);
    }

    vec3 surf(float type, float id, float u, float v) {
      if (type < 0.5) {
        // Organic cupped petal with golden-angle phyllotaxis
        float l = id / 23.0;
        float ang = id * 2.3999632;
        float uu = u * (1.0 - 0.24 * v * v * v * v - 0.05 * v * v);
        float len = mix(0.92, 1.68, pow(l, 0.75));
        float r = 0.015 + 0.09 * l;
        float y = 0.34 * (1.0 - l) * (1.0 - l) * open - 0.04 * l;
        float stepLen = (uu * len) / 8.0;

        for (int i = 0; i < 8; i++) {
          float s = (float(i) + 0.5) / 8.0 * uu;
          float bloomTh = mix(0.75, 1.62, l)
                        - mix(1.05, 1.35, l) * smoothstep(0.0, 0.78, s)
                        + mix(0.10, 2.05, l * l) * smoothstep(0.66, 1.0, s);
          float budTh = mix(0.55, 1.05, l) - mix(0.90, 1.55, l) * s;
          float th = mix(budTh, bloomTh, open);
          r += sin(th) * stepLen;
          y += cos(th) * stepLen;
        }

        float wide = pow(sin(3.14159265 * min(uu * 0.55 + 0.07, 1.0)), 0.55);
        float halfSpan = mix(2.1, 1.02, l) * wide;
        float t = ang + v * halfSpan * mix(1.1, 1.0, open);
        float wave = uu * uu * uu * (0.15 + 0.85 * open);
        r += wave * (0.045 * sin(v * 6.0 + id * 3.0) + 0.02 * sin(v * 13.0 + id)) + 0.07 * v * v * uu * open;
        y += wave * (0.05 * sin(v * 4.0 + id * 1.7) + 0.018 * sin(v * 11.0)) - 0.05 * v * v * wave;
        r = max(r, 0.01) * (1.0 + 0.02 * fract(id * 0.37));
        float egg = mix(0.84, 1.0, open);
        return vec3(r * egg * cos(t), y * mix(1.20, 1.0, open), r * egg * sin(t));
      }

      if (type < 1.5) {
        // Slight natural curve along the stem
        float t = v * 3.14159265;
        float sway = 0.045 * sin(u * 2.4 + 0.4);
        return vec3(0.032 * cos(t) + sway, -2.35 * (1.0 - u), 0.032 * sin(t) + 0.02 * cos(u * 2.0));
      }

      if (type < 2.5) {
        // Botanical leaves along the stem
        float ang = id * 2.3 + 0.4;
        float w = 0.22 * sin(3.14159265 * u) * (1.0 - 0.42 * u);
        float x = u * 0.64;
        float z = v * w;
        float base = -1.72 + id * 0.42;
        float y = base + 0.30 * sin(2.2 * u) - 0.12 * u * u + 0.06 * abs(v) * sin(3.14159265 * u);
        return vec3(x * cos(ang) - z * sin(ang), y, x * sin(ang) + z * cos(ang));
      }

      // Five sepals cradling the base of the bloom
      float ang = id * 1.256637;
      float w = 0.095 * (1.0 - u);
      float r = 0.03 + u * 0.52;
      float y = -0.06 + 0.16 * sin(u * 2.2) - 0.25 * u * u;
      return vec3(r * cos(ang) - v * w * sin(ang), y, r * sin(ang) + v * w * cos(ang));
    }

    void main() {
      float type = a.x, id = a.y, u = a.z, v = a.w;
      vec3 p = surf(type, id, u, v);
      vec3 right = normalize(surf(type, id, u, v + 0.02) - surf(type, id, u, v - 0.02));
      vec3 up = surf(type, id, min(u + 0.01, 1.0), v) - surf(type, id, max(u - 0.01, 0.0), v);
      up = normalize(up - right * dot(up, right));
      if (type > 0.5 && type < 1.5) {
        vec3 tmp = right;
        right = up;
        up = tmp;
      }

      vec2 c = vec2(float(gl_VertexID & 1) - 0.5, float(gl_VertexID >> 1) - 0.5);
      float h = type < 0.5 ? 0.022 : 0.019;
      float w = h * b.z * 2048.0 / 64.0;

      float row = floor((p.y + 3.0) * 14.0) + floor(time * 12.0);
      float burst = step(0.45, hash(row));
      p.x += glitch * (hash(row * 1.7) - 0.5) * 1.1 * burst + glitch * (b.w - 0.5) * 0.35;
      p.y += glitch * (hash(b.w * 91.0) - 0.5) * 0.25;
      float stretch = 1.0 + glitch * burst * 3.5 * b.w;

      vec3 pos = p + right * c.x * w * stretch * (1.0 + 0.4 * soft) + up * c.y * h * (1.0 + 3.5 * soft);
      gl_Position = VP * vec4(pos, 1.0);
      uv = vec2(b.x + (c.x + 0.5) * b.z, b.y + (0.5 - c.y) * 64.0 / 1920.0);

      if (type < 0.5) {
        float l = id / 23.0;
        vec3 n = normalize(cross(right, up));
        float light = 0.82 + 0.28 * abs(dot(n, normalize(vec3(0.35, 0.85, 0.4))));
        vec3 base = mix(vec3(0.62, 0.12, 0.27), vec3(0.95, 0.42, 0.58), smoothstep(0.05, 0.9, u));
        float rim = max(smoothstep(0.975, 0.99, u), smoothstep(0.97, 0.99, abs(v)) * 0.7);
        base = light * (0.66 + 0.56 * fract(id * 0.6180339)) * mix(0.76, 1.05, smoothstep(0.1, 0.8, u)) * base;
        base = mix(base, vec3(1.0, 0.74, 0.84), rim * 0.6);
        base = mix(base, vec3(0.98, 0.56, 0.70), 0.22 * step(0.92, b.w));
        col = vec4(mix(base, vec3(1.0, 0.42, 0.95), glitch), 0.86);
      } else {
        col = vec4(mix(vec3(0.18, 0.42, 0.32), vec3(0.55, 0.78, 0.64), b.w), 0.86);
        col.rgb = mix(col.rgb, vec3(0.35, 1.0, 0.70), glitch);
      }
    }`;

    const FS = `#version 300 es
    precision mediump float;
    in vec2 uv;
    in vec4 col;
    uniform sampler2D tex;
    uniform float dim;
    uniform mediump float soft;
    out vec4 o;

    void main() {
      if (soft > 0.5) {
        o = vec4(col.rgb * dim, 0.03);
        return;
      }
      float m = texture(tex, uv).a;
      float al = (m + 0.46) * col.a;
      if (al < 0.05) discard;
      o = vec4(col.rgb * dim * (0.82 + 0.32 * m), min(al, 1.0));
    }`;

    function compileShader(type, src) {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
        throw new Error(gl.getShaderInfoLog(s));
      }
      return s;
    }

    const prog = gl.createProgram();
    gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, VS));
    gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(prog));
    }
    gl.useProgram(prog);

    function bindInstanceAttr(name, data) {
      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(prog, name);
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, 4, gl.FLOAT, false, 0, 0);
      gl.vertexAttribDivisor(loc, 1);
    }

    bindInstanceAttr("a", A);
    bindInstanceAttr("b", B);

    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, atlas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);

    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

    const U = name => gl.getUniformLocation(prog, name);
    const uVP = U("VP");
    const uOpen = U("open");
    const uGl = U("glitch");
    const uT = U("time");
    const uDim = U("dim");
    const uSoft = U("soft");

    // ---------- Camera & bloom choreography: [sec, open, dist, elev, azim, targetY] ----------
    const KEYS = [
      [0.0,  0.00, 3.3,  0.06, 0.0,  0.15],
      [2.2,  0.00, 2.8,  0.08, 0.5,  0.40],
      [4.6,  0.05, 2.4,  0.14, 1.0,  0.58],
      [6.0,  0.45, 2.2,  0.62, 1.4,  0.45],
      [7.8,  0.90, 2.5,  0.80, 1.8,  0.25],
      [9.4,  1.00, 2.1,  0.95, 2.1,  0.25],
      [12.0, 1.00, 2.4,  0.55, 2.6,  0.20],
      [13.6, 1.00, 1.8, -0.55, 3.0, -0.10],
      [15.0, 1.00, 2.0, -0.35, 3.3, -0.10],
      [16.3, 1.00, 2.7,  0.36, 3.7,  0.28],
      [19.0, 1.00, 2.6,  0.46, 4.5,  0.28],
      [21.8, 1.00, 2.8,  0.34, 5.3,  0.25],
      [24.0, 1.00, 3.6, -0.16, 6.0, -0.60],
      [26.5, 1.00, 3.9, -0.12, 6.5, -0.75],
    ];

    function sampleKeyframes(t) {
      let i = 0;
      while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
      const p = KEYS[i];
      const q = KEYS[i + 1];
      let f = Math.min(1, Math.max(0, (t - p[0]) / Math.max(1e-5, q[0] - p[0])));
      f = f * f * (3 - 2 * f);
      return p.map((v, j) => v + (q[j] - v) * f);
    }

    function viewProj(dist, el, az, ty, aspect) {
      const eye = [
        dist * Math.cos(el) * Math.sin(az),
        ty + dist * Math.sin(el),
        dist * Math.cos(el) * Math.cos(az),
      ];
      const norm = v => {
        const l = Math.hypot(...v) || 1;
        return v.map(x => x / l);
      };
      const cross = (a, b) => [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
      ];
      const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

      const z = norm([eye[0], eye[1] - ty, eye[2]]);
      const x = norm(cross([0, 1, 0], z));
      const y = cross(z, x);

      const V = [
        x[0], y[0], z[0], 0,
        x[1], y[1], z[1], 0,
        x[2], y[2], z[2], 0,
        -dot(x, eye), -dot(y, eye), -dot(z, eye), 1,
      ];

      const f = 1 / Math.tan(0.36);
      const near = 0.05;
      const far = 40;
      const Pm = [
        f / Math.max(1, aspect * 1.25) * Math.min(1, 1 / aspect * 0.9), 0, 0, 0,
        0, 0, 0, 0,
        0, 0, (far + near) / (near - far), -1,
        0, 0, (2 * far * near) / (near - far), 0,
      ];
      Pm[5] = Pm[0] * aspect;

      const M = new Float32Array(16);
      for (let c = 0; c < 4; c++) {
        for (let r = 0; r < 4; r++) {
          for (let k = 0; k < 4; k++) {
            M[c * 4 + r] += Pm[k * 4 + r] * V[c * 4 + k];
          }
        }
      }
      return M;
    }

    // ---------- Close-up phrase mosaic (10s - 15s) ----------
    const words = [];
    {
      const m = document.createElement("canvas").getContext("2d");
      m.font = "52px Georgia, serif";
      let k = 0;
      for (let row = 0; row < 30; row++) {
        let x = -1300 - rnd() * 200;
        while (x < 1300) {
          const s = P[(k++ * 37) % P.length];
          const w = m.measureText(s).width;
          const size = 0.8 + rnd() * 0.45;
          words.push({
            s,
            size,
            x: (x + w * size / 2) / 1000,
            y: (row - 14.5) * 0.072 + (rnd() - 0.5) * 0.02,
            r: rnd() < 0.07 ? (rnd() - 0.5) * 2.4 : (rnd() - 0.5) * 0.09,
          });
          x += w * size + 26;
        }
      }
    }

    function closeUp(t, W, H) {
      const a = Math.max(0, Math.min((t - 9.3) / 0.6, 1, (14.2 - t) / 0.8));
      if (a <= 0) return;
      const p = Math.max(0, t - 9.3) / 4.9;
      const zoom = 0.42 + Math.pow(p, 1.7) * 4.2;

      g2.save();
      g2.translate(W / 2, H / 2);
      g2.rotate(-0.35 + 0.42 * Math.min(1, p * 1.8) + Math.pow(p, 3) * 1.3);
      g2.scale(zoom, zoom);
      g2.textAlign = "center";
      g2.textBaseline = "middle";
      g2.shadowColor = "#000000";
      g2.shadowBlur = 10;

      for (const w of words) {
        const d = Math.hypot(w.x, w.y * 1.25);
        if (p < 0.35 && d > 0.45 + p * 2) continue;
        g2.save();
        g2.translate(w.x * W, w.y * W);
        g2.rotate(w.r);
        g2.font = `${W * 0.052 * w.size}px Georgia, serif`;
        g2.fillStyle = `rgba(${w.size > 1 ? "172,205,190" : "128,160,150"},${a * (w.size > 1 ? 0.95 : 0.65)})`;
        g2.fillText(w.s, 0, 0);
        g2.restore();
      }
      g2.restore();
    }

    // ---------- Soft bloom glow ----------
    const small = document.createElement("canvas");
    const sg = small.getContext("2d");

    function glow(a, W, H) {
      small.width = Math.max(1, (W / 7) | 0);
      small.height = Math.max(1, (H / 7) | 0);
      sg.clearRect(0, 0, small.width, small.height);
      sg.drawImage(glc, 0, 0, small.width, small.height);
      g2.save();
      g2.globalCompositeOperation = "lighter";
      g2.globalAlpha = a;
      g2.drawImage(small, 0, 0, W, H);
      g2.restore();
    }

    // ---------- Subtle signal glitch accents ----------
    function glitchBars(t, g, W, H) {
      if (g < 0.02) return;
      const k = glc.width / Math.max(1, W);
      const tick = Math.floor(t * 14);
      const r = n => {
        const x = Math.sin(n * 127.1 + tick * 311.7) * 43758.5453;
        return x - Math.floor(x);
      };

      g2.save();
      g2.globalCompositeOperation = "lighter";
      for (let i = 0; i < 70; i++) {
        const y = r(i) * H;
        const h = 2 + r(i + 100) * 13;
        const dx = (r(i + 200) - 0.5) * W * 0.55 * g;
        const stretch = 1 + r(i + 300) * 1.3 * g;
        g2.globalAlpha = (0.25 + 0.55 * r(i + 400)) * g;
        g2.drawImage(glc, 0, y * k, glc.width, h * k, W / 2 - (W * stretch) / 2 + dx, y, W * stretch, h);
      }

      g2.globalCompositeOperation = "source-over";
      g2.imageSmoothingEnabled = false;
      for (let i = 0; i < 34 * g; i++) {
        const x = r(i + 1200) * W;
        const y = r(i + 1300) * H;
        const bw = 18 + r(i + 1400) * 70;
        const bh = 8 + r(i + 1500) * 30;
        g2.globalAlpha = 0.75 * g;
        g2.drawImage(glc, x * k, y * k, bw * k / 3, bh * k / 3, x + (r(i + 1600) - 0.5) * 50, y, bw, bh);
      }

      for (let i = 0; i < 80 * g; i++) {
        g2.fillStyle = ["#c94fae", "#e8dbe8", "#4fd99a", "#07040a"][i % 4];
        g2.globalAlpha = (0.1 + r(i + 500) * 0.4) * g;
        g2.fillRect(r(i + 600) * W * 1.1 - W * 0.1, r(i + 700) * H, r(i + 800) * W * 0.18, 1 + r(i + 900) * 5);
      }

      g2.globalAlpha = 0.9 * g;
      g2.font = `${W * 0.03}px Georgia, serif`;
      for (let i = 0; i < 34 * g; i++) {
        g2.fillStyle = i % 3 ? "#e9d6e6" : "#8dffc4";
        g2.fillText(
          P[(i * 11 + Math.floor(t * 3)) % P.length],
          r(i + 1000) * W * 0.95,
          i % 3 ? r(i + 1100) * H : H * (0.72 + r(i + 1100) * 0.27)
        );
      }
      g2.restore();
    }

    // ---------- Live phrase stream panel ----------
    const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    function codePanel(t) {
      const pos = Math.min(t / 16, 1) * P.length;
      const last = Math.min(Math.floor(pos), P.length - 1);
      let out = "";
      for (let i = Math.max(0, last - 6); i <= last; i++) {
        const s = i === last && t < 16 ? P[i].slice(0, Math.ceil((pos % 1) * P[i].length)) : P[i];
        out += `<em>${i + 1}</em>{ "phrase": <u>"${esc(s)}"</u> }\n`;
      }
      $("pre").innerHTML = out;
    }

    // ---------- Animation loop ----------
    let start = performance.now();
    let paused = false;
    let held = 0;

    fx.onclick = () => {
      paused = !paused;
      if (!paused) start = performance.now() - held * 1000;
    };

    function frame(now) {
      const t = window.FIXED_T ?? (paused ? held : ((Math.max(0, now - start) / 1000) % DURATION));
      held = t;

      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const W = Math.max(1, glc.clientWidth);
      const H = Math.max(1, glc.clientHeight);
      if (glc.width !== Math.round(W * dpr) || glc.height !== Math.round(H * dpr)) {
        for (const c of [glc, fx]) {
          c.width = Math.round(W * dpr);
          c.height = Math.round(H * dpr);
        }
      }

      const [, open, dist, el, az, ty] = sampleKeyframes(t);
      const glitch = t < 5.8 ? Math.min(1, (5.8 - t) / 2.6) : Math.max(0, (t - 25.6) / 0.8);
      const count = t < 9.5
        ? Math.floor(TOTAL * (1 - Math.pow(1 - t / 9.5, 2.4)) * 0.96 + TOTAL * 0.04)
        : TOTAL;

      gl.viewport(0, 0, glc.width, glc.height);
      gl.clearColor(0.027, 0.012, 0.035, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

      gl.uniformMatrix4fv(uVP, false, viewProj(dist, el, az, ty, W / H));
      gl.uniform1f(uOpen, open);
      gl.uniform1f(uGl, glitch);
      gl.uniform1f(uT, t);
      gl.uniform1f(uDim, 1.0 - 0.8 * Math.max(0, Math.min((t - 9.2) / 0.5, 1, (13.4 - t) / 0.8)));

      gl.uniform1f(uSoft, 0.0);
      gl.depthMask(true);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count);

      gl.uniform1f(uSoft, 1.0);
      gl.depthMask(false);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, count);
      gl.depthMask(true);

      g2.setTransform(dpr, 0, 0, dpr, 0, 0);
      g2.clearRect(0, 0, W, H);
      glow(0.08 + 0.6 * glitch, W, H);
      closeUp(t, W, H);
      glitchBars(t, glitch, W, H);

      const q = Math.max(0, Math.min((t - 22) / 0.8, 1, (25.6 - t) / 0.6));
      if (q > 0) {
        g2.textAlign = "center";
        g2.fillStyle = `rgba(242, 215, 230, ${q * 0.92})`;
        g2.font = `italic ${W * 0.032}px Georgia, serif`;
        g2.fillText("Love has no language,", W / 2, H - 56);
        g2.fillText("yet every language knows how to express it.", W / 2, H - 30);
        g2.textAlign = "left";
      }

      $("n").textContent = count.toLocaleString("en-US");
      $("clock").textContent = "00:" + String(Math.floor(t)).padStart(2, "0");
      $("line").style.width = `${(t / DURATION) * 100}%`;

      const milestones = [0, 3.5, 6, 22];
      [...document.querySelectorAll("#time span")].slice(0, 4).forEach((elSpan, idx) => {
        elSpan.className = t >= milestones[idx] ? "on" : "";
      });

      codePanel(t);
      requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
  </script>
</body>
</html>
"""


def main() -> None:
    assert len(PHRASES_117) == 117, f"Expected 117 phrases, got {len(PHRASES_117)}"
    page = HTML_TEMPLATE.replace("__PHRASES_JSON__", json.dumps(PHRASES_117, ensure_ascii=False))

    # Try writable directories in order (useful on restricted tablets or mobile shells)
    candidates = (
        Path.cwd(),
        Path.home() / "Documents",
        Path(tempfile.gettempdir()),
    )
    for folder in candidates:
        target = folder.resolve() / "index.html"
        try:
            target.write_text(page, encoding="utf-8")
        except OSError:
            continue
        print("Saved:", target)
        webbrowser.open(target.as_uri())
        return

    print("Could not save index.html: no writable directory available.")


if __name__ == "__main__":
    main()