---
date: 2025-04-01
category:
  - 【Emma】Worlde 小游戏
tag:
  - 游戏
  - 词汇
excerpt: <p>网页版 Wordle，附解题器、按字母规律查词和简单词典。</p>
---

# Wordle

---

## 游戏

<details class="gx-fold"><summary>玩法简介</summary>
<p>在 6 次机会内猜出一个 5 个字母的英文单词。每次输入一个有效单词并确认，格子随即着色：绿色表示字母正确且位置正确；黄色表示单词中含有该字母，但位置不对；灰色表示单词中没有该字母。根据反馈缩小范围，直至猜中。刷新网页即可重新开始。</p></details>

<div style="transform: scale(0.8); transform-origin: 0 0;">
    <iframe src="https://wordle-2qj.pages.dev/" width="100%" height="600px" style="border: none;"></iframe>
</div>

___

## 解题器

<details class="gx-fold"><summary>解题器简介</summary>
<p>依次录入每次猜测及其颜色反馈，解题器据此筛出仍然可能的单词，并按信息熵推荐下一次最值得猜的单词。信息熵越高，表示这一猜平均能排除的候选词越多。重复录入，直至候选词只剩一个。</p></details>

<div style="transform: scale(0.8); transform-origin: 0 0;">
    <iframe src="https://wordle-2qj.pages.dev/solver/" width="100%" height="600px" style="border: none;"></iframe>
</div>
___

## 查词

<details class="gx-fold"><summary>查词简介</summary>
<p>按已知条件检索 5 个字母的单词。用正则表达式描述字母与位置，例如 <code>^a.e..$</code> 表示第一个字母是 a、第三个字母是 e；词表中符合条件的单词会列出，适合在猜词卡住时寻找思路。</p></details>
<div style="transform: scale(0.8); transform-origin: 0 0;">
    <iframe src="https://wordle-2qj.pages.dev/lookup/" width="100%" height="600px" style="border: none;"></iframe>
</div>
___

## 词典

<details class="gx-fold"><summary>词典简介</summary>
<p>输入一个英文单词，即可查看它的释义。界面极简，适合在游戏或解题时快速确认一个词的意思。</p></details>
<div style="transform: scale(0.8); transform-origin: 0 0;">
    <iframe src="https://wordle-2qj.pages.dev/dict/" width="100%" height="600px" style="border: none;"></iframe>
</div>
