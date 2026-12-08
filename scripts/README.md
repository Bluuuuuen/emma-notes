# 日语 HTML 自动同步

双击项目根目录的 **启动日语自动同步.command**，保持打开的终端窗口。

- 准备好后会自动在浏览器打开 Japanese 页面；已经在运行时再次双击，只会打开页面。
- 默认监听桌面 `日语/日语上册_新版/`。
- 保存离线版 HTML，或修改导入脚本、返回按钮、时间修正后，本地页面都会自动更新。
- 预览地址：<http://127.0.0.1:8870/emma-notes/japanese/>。
- 按 `Ctrl+C` 停止同步和预览；下次使用时再次双击启动。
- 同步方向是离线版 → 网页版。
- 被 iCloud 移到云端的文件会先下载；同步失败后每 20 秒自动重试。

终端也可运行：

```sh
yarn docs:dev
```

移动了源文件夹时：

```sh
yarn docs:dev --source "/新的路径/日语上册_新版"
```

只同步、不启动预览：

```sh
yarn japanese:watch
```

同步只写入本地项目，不自动提交或推送 Git。线上网站仍使用现有的 GitHub Actions：推送到 `main` 后自动构建部署。

## 网站结构（按语言组织）

| 位置 | 内容 |
|---|---|
| `docs/<language>/README.md` | 一门语言的首页，例如 `docs/japanese/` |
| `docs/.vuepress/public/learn/<语言代码>/<级别>/` | 听读、练习网页和录音，例如 `ja/beginner` |
| `content/<语言代码>/<级别>/` | 题目、答案、录音时间修正等数据 |

新增一门语言：建首页，在 `docs/.vuepress/config.js` 导航和首页 `docs/README.md` 各加一个入口。
