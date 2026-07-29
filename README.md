# 紅樓夢 · Dream of the Red Chamber

> A bilingual narration web app of Cao Xueqin's masterpiece (曹雪芹《紅樓夢》),
> designed for high school graduates in both English and 简体中文.

**[🔴 Live Demo on GitHub Pages](https://pimplesonnose.github.io/dream-of-the-red-chamber/)**

---

[English](#english) | [简体中文](#简体中文)

---

## English

A 12-beat illustrated narration of *Dream of the Red Chamber* (《紅樓夢》), one of China's Four Great Classical Novels. Each beat is presented in English and Simplified Chinese (with tone-marked pinyin), narrated by neural voices via Microsoft Edge TTS.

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
git clone https://github.com/PimplesOnNose/dream-of-the-red-chamber.git
cd dream-of-the-red-chamber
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

一个关于曹雪芹《红楼梦》的十二幕双语 narrated web 应用，面向高中毕业生。每幕配有英文和简体中文（附拼音行），由微软 Edge TTS Neural 语音朗读。

### 功能一览

| 功能 | 说明 |
|---|---|
| **12 幕** | 从灵石投胎到宝玉出家，完整故事弧线，约45分钟 |
| **双语** | 英文 / 简体中文切换，中文页附带独立拼音块 |
| **朗读** | 英文：`en-US-ChristopherNeural`（男声，史诗叙事风格）· 中文：`zh-CN-XiaoxiaoNeural`（女声，语速 -5%） |
| **插图** | 13 幅工笔画，以清代绢本画风生成（Cloudflare FLUX） |
| **设计** | 宋 Design System · 天青 · 粉青 · 明暗主题切换 |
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

## Design Vision & 设计理念

### English

*Dream of the Red Chamber* is often called the most challenging of China's Four Great Classical Novels — 120 chapters, hundreds of characters, poems within poems, and a philosophical density that can daunt even devoted readers. For high school graduates encountering it for the first time, the barrier is not interest but access. This app is our answer to that problem.

**Twelve beats, not a hundred and twenty chapters.** We chose the twelve most pivotal scenes — the Stone's origin, Daiyu's arrival, the Grand View Garden, the Poetry Club, the burial of blossoms, the beating, the wedding deception, the seizure, the awakening — because each one is a microcosm of the novel's central themes: love, illusion, the transience of beauty, and the cost of a life lived between two worlds. Each beat is 250–400 words, readable in under two minutes, or listenable as a five-minute narrated passage. The full arc lands at under an hour — enough to feel the weight of the story without the exhaustion.

**The Song Dynasty 宋 aesthetic is not decoration; it is philosophy.** The novel's emotional register is one of restrained melancholy — beauty and grief arriving hand in hand, as Cao Xueqin tells us in the Poetry Club chapter. The Song design system embodies exactly this sensibility: 簡 (restraint), 物 (natural reference), 微 (the almost, the barely-there). The 天青 (sky-after-rain) blue, the 黛 (eyebrow-ink) purple, the 茶褐 (aged tea) brown — these are colors named after moments in the natural world, and they carry a quiet authority that a generic palette cannot. The dark/light theme toggle lets readers move between the warmth of daytime ink-wash scrolls and the cool stillness of a moonlit library.

**Bilingual from the ground up.** Every page exists simultaneously in English and 简体中文, with the Chinese accompanied by a pinyin block rendered as a separate stanza below the characters — not inline ruby, but a visible, breathable line of text that lets a reader who is still learning Chinese follow the original prose phonetically. The language toggle is a single keystroke (`L`); the two texts are intended to be read together, the English illuminating the Chinese and the Chinese deepening the English.

**Gongbi 工筆 illustrations.** The Qing dynasty artists who illustrated Honglou Meng — Sun Wen, Xu Baozhuan, Fei Danxu — worked in gongbi, the meticulous fine-line brush technique on silk. Their images are spare, dignified, and emotionally precise. The FLUX-generated illustrations in this app use a fixed prompt template tuned to that tradition: mineral pigments, ample negative space, Qing encyclopedia illustration style, one accent of cinnabar red. The result is images that feel like they could have appeared alongside a 1791 woodblock edition — which is exactly what the novel deserves.

**Narration is not an extra; it is the medium.** Classical Chinese literature was meant to be heard. The Edge TTS voices were chosen deliberately: Christopher (male, authoritative, tagged 'Novel') for English, and Xiaoxiao (female, warm, also tagged 'Novel') for Chinese, slowed 5% to give the sentences room to breathe. Auto-advance means a reader can lie back and let the story carry them — the way it was meant to be experienced.

### 简体中文

《红楼梦》常被认为是中国古典小说四名著中最难亲近的一部——一百二十回，数百人物，诗中诗，哲学密度极高，令许多年轻读者望而却步。对本应用的高中毕业生读者而言，障碍不在兴趣，而在入口。本项目正是对这个问题的回答。

**十二幕，非一百二十回。** 我们选取最关键的十二个场景：灵石投胎、黛玉进府、大观园、诗社、葬花、挨打、掉包、抄家、觉醒——每一幕都是小说核心主题的缩影：爱、幻灭、美的无常、两世界之间的人生代价。每幕二百五十至四百字，阅读不超过两分钟，或作为五分钟的朗读段落。完整故事弧线不足一小时——足以感受份量，又不致疲惫。

**宋 Design System 不是装饰，而是哲学。** 小说的情感基调是克制的忧伤——美与悲从来同行。宋设计系统的核心正是这种质感：简（restraint）、物（natural reference）、微（the barely-there）。天青、黛、茶褐——这些以自然瞬间命名的颜色，带有一種低音的力量。明暗切换让读者在日间水墨卷轴的温暖与月夜书室的清冷之间移动。

**双语从底层构建。** 每页同时存在英文与简体中文，中文附带独立拼音块——不是内嵌注音，而是一行可见、可呼吸的空间，使仍在学习汉语的读者能跟随原作的音韵。语言切换只需一键（`L`）；两种文本意图是一起阅读的，英文照亮中文，中文深化英文。

**工笔插图。** 清代为《红楼梦》绘图的画师——改琦、孙温、费丹旭——都用工笔画法，细笔傅彩，绢本设色。他们的图像简洁、尊严、情感精确。本应用的工笔插图用固定提示模板生成：矿物颜料，大量留白，清代百科全书插图风格，一点朱砂红作点睛。效果仿佛 1791 年刻本插图——这正是这部小说应得的样貌。

**朗读不是附加功能，它就是媒介。** 古典中国文学本是为耳朵而写的。Edge TTS 的语音选择经过深思熟虑：Christopher（男声，权威感，标注 Novel）用于英文；Xiaoxiao（女声，温暖，同标 Novel）用于中文，语速 −5% 让句子有呼吸空间。自动进阶意味着读者可以让自己被故事带走——这正是它应有的阅读方式。

这本不是翻译或消遣之作。它是一次关于爱、无常与觉醒的当代讲述。

---

## Credits / 致谢

- **Author**: Cao Xueqin 曹雪芹 · Qing Dynasty, c. 1750
- **Illustrations**: Cloudflare FLUX · gongbi 工筆 silk-painting style
- **Narration**: Microsoft Edge TTS (Neural Voices)
- **Pinyin**: `pypinyin` library
- **Design**: Song Dynasty 宋 Design System · MIT License

## License / 许可证

MIT — feel free to fork, adapt, or use as a template for other literary projects. / 随意 Fork、改编，或用作其他文学项目模板。

---

_Crafted with 🤖 [Pi](https://pi.dev) · [StepFunAI](https://platform.stepfun.ai/) · MIT License_

[🔴 **Live Demo →**](https://pimplesonnose.github.io/dream-of-the-red-chamber/)
