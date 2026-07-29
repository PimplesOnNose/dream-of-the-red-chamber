#!/usr/bin/env python3
"""
dream-of-the-red-chamber  |  build.py
One-shot orchestrator — idempotent, resumable.

Generates:
  • assets/images/cover.png + page_01..12.png   (Cloudflare flux-1-schnell)
  • assets/audio/en/page_01..12.mp3             (edge-tts, Christopher male/normal speed)
  • assets/audio/zh/page_01..12.mp3             (edge-tts, Xiaoxiao female/rate=-5%)
  • index.html                                  (Song Dynasty design system)

Run:
  python3 build.py
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# ──────────────────────────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent
CONTENT = BASE / "content"
ASSETS = BASE / "assets"
IMG_DIR = ASSETS / "images"
AUDIO_EN = ASSETS / "audio" / "en"
AUDIO_ZH = ASSETS / "audio" / "zh"

for d in [IMG_DIR, AUDIO_EN, AUDIO_ZH]:
    d.mkdir(parents=True, exist_ok=True)

BEATS = json.loads((CONTENT / "beats.json").read_text(encoding="utf-8"))
META = BEATS["meta"]

# edge-tts CLI binary (installed via pipx/pip)
EDGE_TTS = Path(shutil.which("edge-tts") or "edge-tts")

# Cloudflare credentials
ENV_PATH = Path.home() / ".pi" / "agent" / ".env"
CF_VARS: dict[str, str] = {}
if ENV_PATH.exists():
    for line in ENV_PATH.read_text().splitlines():
        m = re.match(r'^([A-Z_]+)=(.*)$', line.strip())
        if m:
            CF_VARS[m.group(1)] = m.group(2).strip().strip('"')
CF_ID = CF_VARS.get("CLOUDFLARE_ID", "")
CF_KEY = CF_VARS.get("CLOUDFLARE_API_KEY", "")
CF_URL = f"https://api.cloudflare.com/client/v4/accounts/{CF_ID}/ai/run"
CF_MODEL = "@cf/black-forest-labs/flux-1-schnell"

# ──────────────────────────────────────────────────────────────────────────────
# Cloudflare image generation
# ──────────────────────────────────────────────────────────────────────────────
def cf_generate(prompt: str, seed: int, out: Path, *, width: int = 1024, height: int = 576) -> bool:
    if out.exists():
        return False  # already done

    payload = json.dumps({
        "prompt": prompt,
        "width": width,
        "height": height,
        "guidance": 7.5,
        "num_steps": 4,
        "seed": seed,
        "negative_prompt": "modern,photograph,3d render,text,watermark,western style,anime,cartoon,blurry",
    })

    max_retries = 3
    for attempt in range(max_retries):
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{CF_URL}/{CF_MODEL}",
                data=payload.encode(),
                headers={
                    "Authorization": f"Bearer {CF_KEY}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read())

            img_b64 = data.get("result", {}).get("image", "")
            if not img_b64:
                print(f"  ⚠ CF response had no image for {out.name} (attempt {attempt+1})")
                time.sleep(2 ** attempt)
                continue
            img = base64.b64decode(img_b64)
            out.write_bytes(img)
            sz = len(img) / 1024
            print(f"  ✅ Image {out.name} ({sz:.0f} KB, seed={seed})")
            return True
        except Exception as e:
            print(f"  ⚠ CF attempt {attempt+1}/3 failed: {e}", file=sys.stderr)
            time.sleep(2 ** attempt)

    print(f"  ❌ Failed to generate {out.name} after {max_retries} attempts", file=sys.stderr)
    return False


# ──────────────────────────────────────────────────────────────────────────────
# edge-tts audio generation
# ──────────────────────────────────────────────────────────────────────────────
async def _tts_async(text: str, voice: str, rate: str, out: Path) -> bool:
    """Generate audio via edge_tts library."""
    if out.exists():
        return False
    try:
        import edge_tts  # noqa: F811 — lazy import
    except ImportError:
        print("  ❌ edge-tts not installed. Run: pip install edge-tts", file=sys.stderr)
        return False

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out))
    sz = out.stat().st_size / 1024
    print(f"  ✅ Audio {out.name} ({sz:.0f} KB, {voice}, rate={rate})")
    return True


def tts(text: str, voice: str, rate: str, out: Path) -> bool:
    """Sync wrapper for asyncio tts."""
    return asyncio.run(_tts_async(text, voice, rate, out))


# ──────────────────────────────────────────────────────────────────────────────
# HTML rendering
# ──────────────────────────────────────────────────────────────────────────────
def pinyin_literal(text: str) -> str:
    """Render pinyin with tone marks as styled inline spans."""
    # Each pinyin syllable already has tone marks from pypinyin's TONE style
    # We wrap characters in <ruby>-style spans with a separate block below
    words = text.split()
    return " ".join(words)


def render_html() -> str:
    beats = BEATS["beats"]
    total = len(beats)
    meta = META

    # Build beats JS array inline (no router, single page)
    pages_js_parts = []
    for b in beats:
        pages_js_parts.append(f"""
    {{
      id: {b['id']},
      titleEn: {json.dumps(b['title_en'])},
      titleZh: {json.dumps(b['title_zh'])},
      en: {json.dumps(b['en'])},
      zh: {json.dumps(b['zh'])},
      pinyin: {json.dumps(b.get('pinyin', ''))},
      img: 'assets/images/page_{b["id"]:02d}.png',
      audioEn: 'assets/audio/en/page_{b["id"]:02d}.mp3',
      audioZh: 'assets/audio/zh/page_{b["id"]:02d}.mp3',
    }}""")
    pages_js = ",\n".join(pages_js_parts)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Dream of the Red Chamber · 紅樓夢</title>
  <meta name="description" content="A bilingual narration of Cao Xueqin's Dream of the Red Chamber (紅樓夢) for high school graduates.">

  <!-- Song Dynasty Design System -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;500;600;700&family=Noto+Sans+SC:wght@300;400;500;600&family=Ma+Shan+Zheng&family=ZCOOL+XiaoWei&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="song/song.css">

  <style>
    /* ─── Novel-specific overrides on top of Song system ─────────────────── */
    :root {{
      --honglou-red: #8B2E2E;
      --page-gap: 0px;
    }}

    /* Cover */
    .cover-wrap {{
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 2rem;
      position: relative;
      overflow: hidden;
    }}
    .cover-wrap .cover-img {{
      width: min(640px, 92vw);
      max-height: 52vh;
      object-fit: cover;
      border-radius: 4px;
      box-shadow: var(--sg-shadow-card);
      margin-bottom: 2.5rem;
      border: 1px solid var(--sg-border);
    }}
    .cover-seal {{
      display: inline-block;
      border: 3px solid var(--honglou-red);
      color: var(--honglou-red);
      padding: .25rem .8rem;
      font-family: 'Ma Shan Zheng', serif;
      font-size: 1rem;
      letter-spacing: .3em;
      transform: rotate(-4deg);
      margin-bottom: 1.2rem;
      opacity: .85;
    }}
    .cover-title-zh {{
      font-family: 'Ma Shan Zheng', 'ZCOOL XiaoWei', serif;
      font-size: clamp(3rem, 8vw, 6.5rem);
      color: var(--honglou-red);
      line-height: 1.1;
      letter-spacing: .08em;
      margin-bottom: .4rem;
    }}
    .cover-title-en {{
      font-family: 'ZCOOL XiaoWei', serif;
      font-size: clamp(.9rem, 2vw, 1.25rem);
      color: var(--sg-ink-wash);
      letter-spacing: .25em;
      text-transform: uppercase;
      margin-bottom: 1.5rem;
    }}
    .cover-meta {{
      color: var(--sg-ink-faint);
      font-size: .85rem;
      letter-spacing: .1em;
    }}

    /* Navigation bar */
    .nav-bar {{
      position: sticky;
      top: 0;
      z-index: 100;
      background: var(--sg-bg);
      border-bottom: 1px solid var(--sg-border);
      padding: .55rem 1.5rem;
      display: flex;
      align-items: center;
      gap: 1rem;
      flex-wrap: wrap;
      backdrop-filter: blur(8px);
    }}
    .nav-bar .page-indicator {{
      font-family: 'ZCOOL XiaoWei', serif;
      font-size: .85rem;
      color: var(--sg-ink-wash);
      letter-spacing: .1em;
      white-space: nowrap;
    }}
    .nav-bar button {{
      font-family: 'Noto Sans SC', Inter, sans-serif;
    }}
    .nav-bar .spacer {{ flex: 1; }}

    /* Story page */
    .story-page {{
      max-width: 780px;
      margin: 0 auto;
      padding: 3rem 1.5rem 6rem;
      display: none;
      animation: fadePage 0.55s ease both;
    }}
    .story-page.active {{ display: block; }}

    @keyframes fadePage {{
      from {{ opacity: 0; transform: translateY(12px); }}
      to   {{ opacity: 1; transform: translateY(0); }}
    }}

    .page-header {{
      display: flex;
      align-items: flex-start;
      gap: 1.2rem;
      margin-bottom: 2.5rem;
    }}
    .page-num {{
      font-family: 'Ma Shan Zheng', serif;
      font-size: 3.8rem;
      color: var(--honglou-red);
      line-height: 1;
      opacity: .8;
      flex-shrink: 0;
      width: 4rem;
      text-align: center;
    }}
    .page-titles h2 {{
      font-family: 'ZCOOL XiaoWei', 'Noto Serif SC', serif;
      font-size: 1.6rem;
      color: var(--sg-ink);
      margin: 0;
      margin-bottom: .25rem;
    }}
    .page-titles .zh-title {{
      font-family: 'Ma Shan Zheng', serif;
      font-size: 1.4rem;
      color: var(--honglou-red);
      opacity: .85;
    }}
    .page-titles .en-subtitle {{
      font-size: .82rem;
      color: var(--sg-ink-faint);
      letter-spacing: .15em;
      text-transform: uppercase;
    }}

    /* Illustration */
    .page-illu-wrap {{
      margin-bottom: 2.2rem;
      border-radius: 4px;
      overflow: hidden;
      box-shadow: var(--sg-shadow-card);
      border: 1px solid var(--sg-border);
    }}
    .page-illu-wrap img {{
      width: 100%;
      display: block;
      max-height: 52vh;
      object-fit: cover;
      background: var(--sg-surface-alt);
    }}
    .illu-caption {{
      font-size: .75rem;
      color: var(--sg-ink-faint);
      text-align: center;
      padding: .4rem .8rem;
      background: var(--sg-surface-alt);
      letter-spacing: .08em;
    }}

    /* Divider */
    .brush-divider {{
      border: none;
      height: 1px;
      background: linear-gradient(90deg, transparent, var(--honglou-red), transparent);
      opacity: .3;
      margin: 2rem 0;
    }}

    /* Narrative text */
    .narrative-en {{
      font-family: 'Noto Serif SC',Georgia,serif;
      font-size: 1.05rem;
      line-height: 1.9;
      color: var(--sg-ink);
      margin-bottom: 2rem;
    }}
    .narrative-zh {{
      font-family: 'Noto Serif SC',serif;
      font-size: 1.05rem;
      line-height: 2;
      color: var(--sg-ink);
      margin-bottom: 1.5rem;
    }}

    /* Pinyin block — separate block below Chinese, as requested */
    .pinyin-block {{
      font-family: 'Noto Sans SC',Inter,sans-serif;
      font-size: .78rem;
      line-height: 1.9;
      color: var(--sg-ink-faint);
      letter-spacing: .06em;
      padding: .8rem 1.1rem;
      background: var(--sg-surface-alt);
      border-left: 2px solid var(--honglou-red);
      border-radius: 0 4px 4px 0;
      margin-bottom: 2rem;
      white-space: pre-wrap;
      word-break: break-all;
    }}

    /* Audio player */
    .audio-rail {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      z-index: 100;
      background: var(--sg-surface);
      border-top: 1px solid var(--sg-border);
      padding: .5rem 1.5rem;
      display: flex;
      align-items: center;
      gap: .8rem;
      box-shadow: 0 -4px 20px rgba(0,0,0,.06);
      backdrop-filter: blur(8px);
    }}
    .audio-rail button {{
      font-size: 1.1rem;
      min-width: 2.4rem;
    }}
    .audio-rail .progress-wrap {{
      flex: 1;
      height: 4px;
      background: var(--sg-track-bg);
      border-radius: 2px;
      cursor: pointer;
      position: relative;
    }}
    .audio-rail .progress-fill {{
      height: 100%;
      background: var(--honglou-red);
      border-radius: 2px;
      width: 0%;
      transition: width .3s linear;
    }}
    .audio-rail .time-label {{
      font-size: .75rem;
      color: var(--sg-ink-faint);
      white-space: nowrap;
      min-width: 3.2rem;
      text-align: center;
      font-variant-numeric: tabular-nums;
    }}
    .audio-rail .dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--honglou-red); flex-shrink: 0; opacity: 0; transition: opacity .3s; }}
    .audio-rail.playing .dot {{ opacity: 1; animation: pulse 1.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%,100%{{transform:scale(1);opacity:.6}} 50%{{transform:scale(2.2);opacity:1}} }}

    /* Next hint toast */
    .next-toast {{
      position: fixed;
      bottom: 5rem;
      right: 1.5rem;
      z-index: 90;
      background: var(--honglou-red);
      color: #fff;
      padding: .55rem 1.1rem;
      border-radius: 4px;
      font-size: .82rem;
      letter-spacing: .08em;
      opacity: 0;
      transform: translateY(8px);
      transition: opacity .3s, transform .3s;
      pointer-events: none;
    }}
    .next-toast.show {{ opacity: 1; transform: translateY(0); }}

    /* Credits */
    .credits-page {{
      max-width: 580px;
      margin: 0 auto;
      padding: 5rem 1.5rem 8rem;
      text-align: center;
    }}
    .credits-page h2 {{
      font-family: 'Ma Shan Zheng', serif;
      font-size: 2.2rem;
      color: var(--honglou-red);
    }}

    /* Utility helpers */
    .text-center {{ text-align: center; }}
    .hidden {{ display: none !important; }}

    /* Responsive */
    @media (max-width: 560px) {{
      .page-num {{ font-size: 2.4rem; width: 3rem; }}
      .page-titles h2 {{ font-size: 1.25rem; }}
      .narrative-en, .narrative-zh {{ font-size: .95rem; }}
    }}
  </style>
</head>
<body class="sg-body">

<!-- ─── COVER ─────────────────────────────────────────────────────────── -->
<div id="cover" class="cover-wrap">
  <img class="cover-img" src="assets/images/cover.png" alt="Dream of the Red Chamber — gongbi illustration" onerror="this.style.display='none'">
  <div class="cover-seal">四 大 名 著</div>
  <h1 class="cover-title-zh">紅樓夢</h1>
  <p class="cover-title-en">Dream of the Red Chamber</p>
  <p class="cover-meta">曹雪芹 &nbsp;·&nbsp; Cao Xueqin &nbsp;·&nbsp; Qing Dynasty, c. 1750</p>
  <button class="sg-btn sg-btn--solid sg-btn--tianqing" style="margin-top:2.5rem;" onclick="begin()">
    Begin Reading &nbsp;→
  </button>
</div>

<!-- ─── STORY ─────────────────────────────────────────────────────────── -->
<div id="story" class="hidden">

  <nav class="nav-bar">
    <button class="sg-btn sg-btn--sm sg-btn--dai" onclick="prevPage()" title="Previous">←</button>
    <span class="page-indicator" id="pageIndicator">I / XII</span>
    <button class="sg-btn sg-btn--sm sg-btn--dai" onclick="nextPage()" title="Next">→</button>
    <span class="spacer"></span>

    <button class="sg-btn sg-btn--sm" id="langBtn" onclick="toggleLang()" title="Toggle language">
      中 / EN
    </button>
    <button class="sg-btn sg-btn--icon sg-btn--sm" id="autoplayBtn" onclick="toggleAutoplay()" title="Autoplay">▶</button>
    <button class="sg-btn sg-btn--icon sg-btn--sm sg-btn--tianqing" onclick="sgToggleTheme()" title="Toggle theme" style="font-size:.85rem;">◐</button>
  </nav>

  <!-- Pages rendered by JS -->
  <main id="pagesContainer"></main>
</div>

<!-- ─── AUDIO RAIL ────────────────────────────────────────────────────── -->
<div class="audio-rail" id="audioRail">
  <button class="sg-btn sg-btn--icon" onclick="togglePlay()" id="playBtn" title="Play / Pause">▶</button>
  <div class="dot"></div>
  <span class="time-label" id="timeCurrent">0:00</span>
  <div class="progress-wrap" onclick="seek(event)">
    <div class="progress-fill" id="progressFill"></div>
  </div>
  <span class="time-label" id="timeDuration">0:00</span>
</div>

<div class="next-toast" id="nextToast">Next →</div>

<!-- ─── CREDITS ────────────────────────────────────────────────────────── -->
<div id="credits" class="credits-page hidden">
  <h2>文終</h2>
  <p style="margin-top:1rem;color:var(--sg-ink-wash);font-size:.9rem;">
    Dream of the Red Chamber · 紅樓夢<br>
    Cao Xueqin, Qing Dynasty c. 1750
  </p>
  <p style="margin-top:2rem;font-size:.8rem;color:var(--sg-ink-faint);">
    This is a modern bilingual retelling for educational purposes.<br>
    Cover illustration &amp; chapter art generated with Cloudflare FLUX<br>
    in the style of gongbi 工筆 silk painting.<br>
    Narration by Microsoft Edge TTS.
  </p>
  <button class="sg-btn sg-btn--solid sg-btn--tianqing" style="margin-top:2.5rem;" onclick="goCover()">
    ←&ensp;Return to Cover
  </button>
</div>

<!-- Audio elements -->
<audio id="audioEl" preload="metadata"></audio>

<script src="song/song.js" defer></script>
<script>
/* ═══════════════════════════════════════════════════════════════════════
   Dream of the Red Chamber · 紅樓夢
   App logic — no dependencies beyond Song Design System
═══════════════════════════════════════════════════════════════════════ */

const TOTAL = {total};
const pages = [
{pages_js}
];

let state = {{
  page: 0,          // 0-indexed
  lang: 'zh',       // 'zh' | 'en'
  autoplay: false,
  coverShown: true,
}};

// Restore from localStorage
(function loadState() {{
  try {{
    const saved = JSON.parse(localStorage.getItem('hlm_state') || 'null');
    if (saved) Object.assign(state, saved);
  }} catch(e){{}}
}})();

const audioEl  = document.getElementById('audioEl');
const playBtn  = document.getElementById('playBtn');
const progFill = document.getElementById('progressFill');
const tCur     = document.getElementById('timeCurrent');
const tDur     = document.getElementById('timeDuration');
const rail     = document.getElementById('audioRail');
const toast    = document.getElementById('nextToast');

/* ── Rendering ────────────────────────────────────────────────────────── */
function romanNumeral(n) {{
  const vals = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'];
  return vals[n] || String(n+1);
}}

function fmtTime(s) {{
  if (!isFinite(s)) return '0:00';
  const m = Math.floor(s/60), sec = Math.floor(s%60);
  return m + ':' + String(sec).padStart(2,'0');
}}

function renderPages() {{
  const container = document.getElementById('pagesContainer');
  container.innerHTML = pages.map((p, i) => `
<article class="story-page" id="page${{i}}" data-idx="${{i}}">
  <div class="page-header">
    <div class="page-num">${{romanNumeral(i)}}</div>
    <div class="page-titles">
      <span class="en-subtitle">${{i+1}} / ${{TOTAL}}</span>
      <span class="zh-title">${{p.titleZh}}</span>
      <h2>${{p.titleEn}}</h2>
    </div>
  </div>

  <div class="page-illu-wrap">
    <img src="${{p.img}}" alt="Gongbi illustration — ${{p.titleEn}}" loading="lazy"
         onerror="this.style.background='var(--sg-surface-alt)';this.style.minHeight='200px';">
    <div class="illu-caption" lang="zh">工筆 · gongbi · 工筆畫</div>
  </div>

  <hr class="brush-divider">

  <div id="langArea_${{i}}">
    <div class="lang-en" data-lang="en">
      <p class="narrative-en">${{escapeHtml(p.en)}}</p>
    </div>
    <div class="lang-zh hidden" data-lang="zh">
      <p class="narrative-zh">${{escapeHtml(p.zh)}}</p>
      <div class="pinyin-block">${{escapeHtml(p.pinyin)}}</div>
    </div>
  </div>
</article>`).join('');
}}

function escapeHtml(s) {{
  return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}}

/* ── Navigation ───────────────────────────────────────────────────────── */
function showPage(idx) {{
  document.querySelectorAll('.story-page').forEach(el => el.classList.remove('active'));
  const page = document.getElementById('page' + idx);
  if (page) page.classList.add('active');

  document.getElementById('pageIndicator').textContent =
    romanNumeral(idx) + ' / ' + romanNumeral(TOTAL - 1);

  state.page = idx;
  saveState();
  loadTrack();
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}

function nextPage() {{
  if (state.page < TOTAL - 1) showPage(state.page + 1);
  else endStory();
}}
function prevPage() {{
  if (state.page > 0) showPage(state.page - 1);
}}
function endStory() {{
  document.getElementById('story').classList.add('hidden');
  document.getElementById('credits').classList.remove('hidden');
  document.getElementById('audioRail').classList.add('hidden');
  stopPlay();
  state.coverShown = false; saveState();
}}

function goCover() {{
  document.getElementById('credits').classList.add('hidden');
  document.getElementById('story').classList.add('hidden');
  document.getElementById('cover').classList.remove('hidden');
  document.getElementById('audioRail').classList.add('hidden');
  stopPlay();
  state.coverShown = true; saveState();
}}

function begin() {{
  document.getElementById('cover').classList.add('hidden');
  document.getElementById('credits').classList.add('hidden');
  document.getElementById('story').classList.remove('hidden');
  document.getElementById('audioRail').classList.remove('hidden');
  state.coverShown = false;
  if (state.page >= TOTAL) state.page = 0;
  showPage(state.page);
  if (state.autoplay) startPlay();
}}

/* ── Language toggle ──────────────────────────────────────────────────── */
function applyLang() {{
  document.querySelectorAll('.lang-en').forEach(el => {{
    el.classList.toggle('hidden', state.lang !== 'en');
  }});
  document.querySelectorAll('.lang-zh').forEach(el => {{
    el.classList.toggle('hidden', state.lang !== 'zh');
  }});
  document.getElementById('langBtn').textContent = state.lang === 'zh' ? '中 / EN' : 'EN / 中';
  saveState();
}}

function toggleLang() {{
  state.lang = state.lang === 'zh' ? 'en' : 'zh';
  applyLang();
  loadTrack();
  if (state.autoplay) startPlay();
}}

/* ── Audio ────────────────────────────────────────────────────────────── */
function loadTrack() {{
  const p = pages[state.page];
  const src = state.lang === 'zh' ? p.audioZh : p.audioEn;
  if (audioEl.src !== src) {{
    audioEl.src = src;
    audioEl.load();
  }}
}}

function togglePlay() {{
  if (audioEl.paused) startPlay();
  else pausePlay();
}}
function startPlay() {{
  audioEl.play().catch(()=>{{}});
}}
function pausePlay() {{
  audioEl.pause();
}}
function stopPlay() {{
  audioEl.pause();
  audioEl.currentTime = 0;
}}

audioEl.addEventListener('play',  () => {{ rail.classList.add('playing');    playBtn.textContent = '⏸'; }});
audioEl.addEventListener('pause', () => {{ rail.classList.remove('playing'); playBtn.textContent = '▶'; }});
audioEl.addEventListener('ended', () => {{
  rail.classList.remove('playing');
  playBtn.textContent = '▶';
  // Autoplay → advance
  if (state.autoplay) {{
    if (state.page < TOTAL - 1) {{
      toast.classList.add('show');
      setTimeout(() => {{
        toast.classList.remove('show');
        nextPage();
        startPlay();
      }}, 900);
    }} else {{
      state.autoplay = false;
      updateAutoplayBtn();
      saveState();
    }}
  }}
}});

audioEl.addEventListener('timeupdate', () => {{
  if (audioEl.duration) {{
    const pct = (audioEl.currentTime / audioEl.duration) * 100;
    progFill.style.width = pct + '%';
    tCur.textContent  = fmtTime(audioEl.currentTime);
    tDur.textContent  = fmtTime(audioEl.duration);
  }}
}});

function seek(e) {{
  const rect = e.currentTarget.getBoundingClientRect();
  const pct = (e.clientX - rect.left) / rect.width;
  if (audioEl.duration) audioEl.currentTime = pct * audioEl.duration;
}}

/* ── Autoplay ─────────────────────────────────────────────────────────── */
function toggleAutoplay() {{
  state.autoplay = !state.autoplay;
  if (state.autoplay) startPlay();
  updateAutoplayBtn();
  saveState();
}}
function updateAutoplayBtn() {{
  document.getElementById('autoplayBtn').textContent = state.autoplay ? '🔁' : '▶';
  document.getElementById('autoplayBtn').classList.toggle('sg-btn--solid', state.autoplay);
}}
function saveState() {{
  try {{ localStorage.setItem('hlm_state', JSON.stringify(state)); }} catch(e){{}}
}}

/* ── Keyboard shortcuts ───────────────────────────────────────────────── */
document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowRight') nextPage();
  if (e.key === 'ArrowLeft')  prevPage();
  if (e.key === ' ')         {{ e.preventDefault(); togglePlay(); }}
  if (e.key === 'l' || e.key === 'L') toggleLang();
  if (e.key === 'a') toggleAutoplay();
}});

/* ── Init ─────────────────────────────────────────────────────────────── */
renderPages();
applyLang();
updateAutoplayBtn();

if (state.coverShown) {{
  document.getElementById('cover').classList.remove('hidden');
  document.getElementById('story').classList.add('hidden');
  document.getElementById('credits').classList.add('hidden');
}} else if (state.page >= TOTAL) {{
  goCover();
}} else {{
  document.getElementById('cover').classList.add('hidden');
  document.getElementById('story').classList.remove('hidden');
  document.getElementById('credits').classList.add('hidden');
  showPage(state.page);
}}
</script>
</body>
</html>"""


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────
def main() -> None:
    t0 = time.time()

    print("═" * 60)
    print("  Dream of the Red Chamber  ·  紅樓夢  ·  build.py")
    print("═" * 60)

    # ── Check credentials ────────────────────────────────────────────────
    if not CF_ID or not CF_KEY:
        print("\n⚠  CLOUDFLARE_ID / CLOUDFLARE_API_KEY not found in ~/.pi/agent/.env")
        print("   Image generation will be SKIPPED.\n")
    else:
        print(f"   Cloudflare account: {CF_ID[:6]}…  (neurons unlimited OK)\n")

    if not EDGE_TTS.exists():
        print("⚠  edge-tts binary not found — audio generation SKIPPED.\n")
    else:
        print(f"   edge-tts: {EDGE_TTS}\n")

    beats = BEATS["beats"]

    # ── 1. Cover illustration ────────────────────────────────────────────
    print("── Step 1 · Cover illustration ──")
    cover_prompt = (
        "Traditional Chinese gongbi painting, meticulous fine-line brushwork on aged silk, "
        "mineral pigments, restrained elegant composition, a vast moonlit courtyard with two "
        "ancient pavilions reflected in still water, blossoming plum tree, a single young woman "
        "in white looking upward at falling petals, cinnabar red seal mark in corner, Qing dynasty "
        "illustration style, muted earth-toned palette, ample negative space, hand-painted silk "
        "scroll aesthetic, no text, no modern elements"
    )
    cf_generate(cover_prompt, seed=99999, out=IMG_DIR / "cover.png")

    # ── 2. Per-beat illustrations ────────────────────────────────────────
    print("\n── Step 2 · Beat illustrations ──")
    for b in beats:
        cf_generate(b["image_prompt"], b["image_seed"], IMG_DIR / f"page_{b['id']:02d}.png")

    # ── 3. Audio ─────────────────────────────────────────────────────────
    print("\n── Step 3 · Audio narration ──")
    voice_en = META.get("voice_en", "en-US-ChristopherNeural")
    voice_zh = META.get("voice_zh", "zh-CN-XiaoxiaoNeural")
    rate_zh  = META.get("rate_zh", "-5%")

    for b in beats:
        en_text = b["en"]
        zh_text = b["zh"]
        out_en = AUDIO_EN / f"page_{b['id']:02d}.mp3"
        out_zh = AUDIO_ZH / f"page_{b['id']:02d}.mp3"

        if EDGE_TTS.exists():
            # edge-tts CLI: use --write-media flag
            def _tts_cli(text: str, voice: str, rate: str, out: Path) -> bool:
                if out.exists():
                    return False
                # NOTE: rate must be combined with = (single token) to avoid subprocess parsing issues
                cli_rate = f"--rate={rate}" if rate and rate not in ("+0%", "default") else None
                cmd = [
                    str(EDGE_TTS),
                    "--voice", voice,
                    "--text", text,
                    "--write-media", str(out),
                ]
                if cli_rate:
                    cmd += [cli_rate]
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                    if r.returncode != 0:
                        print(f"  ⚠ edge-tts error for {out.name}: {r.stderr[:120]}", file=sys.stderr)
                        return False
                    print(f"  ✅ Audio {out.name} ({voice}, rate={rate or 'default'})")
                    return True
                except subprocess.TimeoutExpired:
                    print(f"  ⚠ edge-tts timed out for {out.name}", file=sys.stderr)
                    return False

            _tts_cli(en_text, voice_en, "+0%", out_en)
            _tts_cli(zh_text, voice_zh, rate_zh, out_zh)
        else:
            print("  (skipped — edge-tts not installed)")

    # ── 4. Render index.html ─────────────────────────────────────────────
    print("\n── Step 4 · Assemble index.html ──")
    html = render_html()
    (BASE / "index.html").write_text(html, encoding="utf-8")
    sz = len(html) / 1024
    print(f"  ✅ index.html written ({sz:.0f} KB)")

    elapsed = time.time() - t0
    print(f"\n{'═'*60}")
    print(f"  Done in {elapsed:.1f}s")
    print(f"  Images : {sum(1 for _ in IMG_DIR.iterdir() if _.suffix=='.png')}  in {IMG_DIR}")
    print(f"  Audio  : {sum(1 for _ in AUDIO_EN.iterdir() if _.suffix=='.mp3')} EN  |  "
          f"{sum(1 for _ in AUDIO_ZH.iterdir() if _.suffix=='.mp3')} ZH")
    print(f"  Output : {BASE / 'index.html'}")
    print(f"{'═'*60}\n")


if __name__ == "__main__":
    main()
