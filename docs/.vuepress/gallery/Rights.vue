<script setup>
import { RouteLink } from 'vuepress/client'
</script>

<template>
  <p class="gx-rights">
    © Emma · 原创内容依
    <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans" target="_blank" rel="license noopener">CC BY-NC-SA 4.0</a>
    授权 · <RouteLink to="/updates.html">更新记录</RouteLink>
  </p>
</template>

<style>
.gx-rights { margin: 0; padding: 16px 20px 22px; text-align: center; font: 12px/1.8 var(--gx-serif); letter-spacing: .08em; color: var(--gx-sepia); background: var(--gx-paper); }
.gx-rights a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
</style>
