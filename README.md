# 紅樓夢 · Dream of the Red Chamber

> A bilingual narration web app of Cao Xueqin's masterpiece (曹雪芹《紅樓夢》),
> designed for high school graduates in both English and 简体中文.

**🔴 [👉 Live Demo on GitHub Pages](https://PimplesOnNose.github.io/dream-of-the-red-chamber/)**

---

[English](#english) | [中文](#简体中文)

---

## English

A 12-beat illustrated narration of *Dream of the Red Chamber* (《紅樓夢》), one of China's Four Great Classical Novels. Each beat is presented in English and Simplified Chinese (with tone-marked pinyin), narrated by voice actors via Microsoft Edge TTS.

### What's inside

| Feature | Detail |
|---|---|
| **12 chapters** | From the Stone's origin to Baoyu's awakening — the full arc in ~45 minutes |
| **Bilingual** | Toggle between English and Chinese (simplified + pinyin block) |
| **Narration** | EN: `en-US-ChristopherNeural` (male, epic Novel voice) · ZH: `zh-CN-XiaoxiaoNeural` (female, slowed 5%) |
| **Illustrations** | 13 gongbi (工筆) paintings generated with Cloudflare FLUX in Qing-dynasty silk-painting style |
| **Design** | Song Dynasty (宋) aesthetic · ink-wash · celadon · dark/light theme toggle |
| **Audio player** | Fixed progress bar · click-to-seek · autoplay with auto-advance to next page |
| **Keyboard shortcuts** | `←` `→` navigate · `Space` play/pause · `L` toggle language · `A` autoplay |
| **No build step** | Single `index.html`, open directly in browser |

### Tech stack

- Song Dynasty design system (Song CSS + JS)
- Cloudflare Workers AI `flux-1-schnell` for image generation
- `edge-tts` (Microsoft Edge Neural Voices) for narration
- `pypinyin` for tone-marked pinyin
- Plain HTML/CSS/JS — no framework, no server required

### Local run

```bash
# Clone
git clone https://github.com/PimplesOnNose/dream-of-the-red-chamber.git
cd dream-of-the-red-chamber

# Open in browser (all assets are pre-baked)
open index.html
# or
python3 -m http.server 8080   # then visit http://localhost:8080
```

### Story beats

1. The Stone's Wish · 石頭的願望
2. Truth and Illusion · 真假之間
3. A Cousin Comes to Stay · 黛玉進賈府
4. Baoyu's Dream · 寶玉入夢
5. The Grand View Garden · 大觀園
6. The Poetry Club · 海棠詩社
7. Burial of the Blossoms · 黛玉葬花
8. Sister Feng Runs the House · 熙鳳理家
9. The Father's Cane · 寶玉挨打
10. A Marriage of Illusions · 掉包計
11. The Fall of the House of Jia · 賈府被抄
12. Awakening · 白茫茫大地真乾淨

---

## 简体中文

一个关于曹雪芹《红楼梦》的十二幕双语 narrated web 应用，面向高中毕业生。每幕配有英文和简体中文（附拼音行），由微软 Edge TTS  Neural 语音朗读。

### 功能一览

| 功能 | 说明 |
|---|---|
| **12 幕** | 从灵石投胎到宝玉出家，完整故事弧线，约45分钟 |
| **双语** | 英文 / 简体中文切换，中文页附带独立拼音块 |
| **朗读** | 英文：`en-US-ChristopherNeural`（男声，史诗叙事风格）· 中文：`zh-CN-XiaoxiaoNeural`（女声，语速 -5%） |
| **插图** | 13 幅工笔画，以清代绢本画风生成（Cloudflare FLUX） |
| **设计** | 宋 Design System  ·  天青  ·  粉青  ·  明暗主题切换 |
| **播放器** | 底部进度条 · 可点击跳转 · 自动播放 · 播完自动翻页 |
| **键盘快捷键** | `←` `→` 翻页 · `Space` 播放/暂停 · `L` 中英切换 · `A` 自动播放 |

### 本地运行

```bash
git clone https://github.com/PimplesOnNose/dream-of-the-red-chamber.git
cd dream-of-the-red-chamber
open index.html
```

### 十二幕标题

1. 石頭的願望
2. 真假之間
3. 黛玉進賈府
4. 寶玉入夢
5. 大觀園
6. 海棠詩社
7. 黛玉葬花
8. 熙鳳理家
9. 寶玉挨打
10. 掉包計
11. 賈府被抄
12. 白茫茫大地真乾淨

---

## 关于本项目

《红楼梦》是中国古典文学的巅峰之作，篇幅浩繁、人物众多，常令年轻读者望而却步。本项目以十二个核心情节为脉络，
用简洁的双语散文重述，配以工笔插图与沉浸式朗读，试图为高中生打开一扇进入这部史诗的门。

这本不是翻译或消遣之作，
它是一次关于爱、无常与觉醒的当代讲述。

---

## Credits

- **Author**: Cao Xueqin 曹雪芹 · 清代约 1750 年
- **Illustrations**: Cloudflare FLUX · gongbi silk-painting style
- **Narration**: Microsoft Edge TTS (Neural Voices)
- **Pinyin**: `pypinyin` library
- **Design**: Song Dynasty Design System · MIT License

---

## License

MIT — feel free to fork, adapt, or use as a template for other literary projects.

---

_Crafted with 🤖 [Pi](https://pi.dev) · [StepFunAI](https://platform.stepfun.ai/) · MIT License_
