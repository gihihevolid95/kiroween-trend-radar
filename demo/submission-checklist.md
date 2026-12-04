# Kiroween 提交检查单（截止：北京时间 2026-12-05 06:00）

> 状态核查于 2026-12-03 10:51（北京时间）。Didit 验证已失败 3 次，4000 积分路已断，
> 本单只走免费版最小版提交；12 月 4 日的积分兑换截止与本提交无关。

## 已完成（2026-12-02 建成实测，2026-12-03 数据已刷新）
- [x] 采集：9 个 RSS 源，2026-12-03 刷新后 525 簇、14 跨源簇、24h 376 条，9/9 源零报错
- [x] 看板：三个视图真实数据，`web/data.json` 生成于 2026-12-03 10:51
- [x] Telegram 推送：测试摘要真实送达私聊
- [x] 仓库文件齐：源码 + `.kiro`（requirements/design/tasks）+ README + MIT LICENSE + SUBMISSION.md
- [x] `.gitignore` 未排除 `.kiro`（Devpost 要求 `.kiro` 在根目录且不在 .gitignore）
- [x] 演示视频脚本：`demo/video-script.md`（约 2 分 35 秒，中文旁白）

## 还差的（按顺序）
- [x] **截图**（2026-12-04 08:52 完成，5 张，真实数据 770 簇）：跑 `demo/take_shots.py`，需下载无头浏览器组件（约 150MB），
      等用户在批准卡上点一下。用户 2026-12-03 14:40（北京时间）已回「继续」，
      下载重发后批准卡 14:54 再次超时，组件仍没下下来（第二次超时）。
      2026-12-03 15:48 核查到的新情况：本机 `pip show playwright` 查无此包，
      `~/.cache/ms-playwright` 只有 4KB 的 `.links` 标记、无浏览器二进制，
      本机也无 Chrome/Firefox 等任何渲染工具——重下之前须先 `pip install playwright`，
      否则 `take_shots.py` 会在 `import playwright` 就失败，光下好 Chromium 也不够。
      **2026-12-03 19:55（北京时间）核查更新**：`playwright` 已装进项目内虚拟环境
      `~/workspace/kiroween-trend-radar/.venv`（`pip install playwright` 走 PyPI 成功，
      `.venv/bin/python -c "import playwright"` 已验真；`.gitignore` 已含 `.venv/`），
      所以只剩 Chromium 二进制这一步。本机 `/opt/meta-chromium/chrome`（Muse Browser 157）
      已实测不可用：无头启动报 Hatch WebGL domain policy、退出码 13，Playwright 指定
      `executable_path` 指向它同样失败。`playwright install chromium` 直连 CDN 与
      SSH 跳板（apolo / mx-desktop）在本准备阶段均被出口限制挡住（代理 reset），
      不要在本阶段重试；走浏览器任务的下载批准仍是唯一可用通道，卡一弹出须在几分钟内点。
      组件下好后跑：`cd ~/workspace/kiroween-trend-radar && .venv/bin/python demo/take_shots.py`
      （注意用 `.venv/bin/python`，系统 python3 没有 playwright）。
      备选：mx-desktop 有 Chrome 158，但本机 SSH 跳板 2026-12-03 第三次被代理 reset，
      仍未能验证；不要在未获批准的情况下改装下载。
- [x] **演示视频**（2026-12-04 09:12 完成 demo/demo-video.mp4，2 分 23 秒，中文旁白）：按 `demo/video-script.md` 录屏 + 旁白，< 3 分钟，传 YouTube 设公开。
      上传处理可能要几小时，12 月 4 日上午前传完最稳。
- [x] **GitHub 公开仓**（2026-12-04 已发布 https://github.com/gihihevolid95/kiroween-trend-radar ，PUBLIC）：本地已 `git init`、文件已暂存（`git status` 显示待提交），
      尚无任何提交。需建公开仓、提交并推送；可能要用户一次授权。
- [ ] **Devpost 提交表**：填应用链接、类别 Frankenstein、如何使用 Kiro；
      文案已预写在 `SUBMISSION.md`，只差 GitHub 与 YouTube 链接占位。提交前用户过一眼。

## 时间账
- 12 月 3 日：冻结功能，截图 + 录视频（今天）
- 12 月 4 日：发 GitHub 公开仓、传 YouTube、填 Devpost 表
- 12 月 5 日 06:00（北京时间）：截止，无延期
