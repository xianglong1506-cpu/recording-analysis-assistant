# 录音助手工作台 · 优化与清理修改规格书（Antigravity Handoff Spec）

- **项目路径**：`/Users/longxiang/.gemini/users/user1/meeting-workbench`
- **技术栈**：Python FastAPI (`server.py`, 监听 `127.0.0.1:8765`) + 原生前端 (`static/index.html`, `static/app.js`, `static/styles.css`) + 独立网页操作手册 (`static/manual.html`)
- **Python 环境**：`/Users/longxiang/.gemini/users/user1/meeting-tools-venv/bin/python`
- **当前状态**：44 条本地记录全部健康（0 卡死、0 报错、0 缺失 HTML 报告），核心功能与独立飞书风格网页手册已上线。本次修改聚焦**一致性修复、新手引导补全、数据安全备份、历史死代码与体积瘦身**。

## 全局硬性约束（修改前必读）

1. **禁止出现平台字样**：所有用户可见界面文案、按钮、Toast 提示与注释中，**不得**出现 `Mac`、`macOS`、`Apple`，统一保持「录音助手 / 系统麦克风 / 系统端侧转写 / 本机」表述。
2. **保留网页版操作指南跳转**：`static/app.js` 中的 `showUserGuide(sectionId)` 必须保留直接打开 `/static/manual.html?v=...` 新标签页的逻辑，**不要**删除 `static/manual.html`、`static/manual_assets/` 或 `static/申请智谱API_Key操作手册.docx`。
3. **保留流式生成与模型兼容逻辑**：不要给智谱 `GLM-5.3-Flash` 传 `thinking: {"type": "disabled"}`（会触发 HTTP 400 `1210`）。
4. **刷新静态缓存版本号**：每次改动 `static/app.js` 或 `static/styles.css` 后，必须同步递增 `static/index.html` 中两处 `?v=20261211-22` 版本号（如改为 `?v=20261212-1`）。

---

## Task 1 [P0]：补齐通用「导入文件」弹窗的文档与图片格式支持

### 问题现状
- 左侧「常用文件库」里的 `+ 上传常用文件`（`#quick-doc-upload-input`）支持 `.pdf,.docx,.doc,.xlsx,.xls,.csv,.pptx,.md,.txt,.png,.jpg,.jpeg,.webp`。
- 但首页卡片与侧边栏「导入」按钮打开的通用弹窗 `#file-input`（`static/index.html:861`）仅配置了 `accept="audio/*,video/*,.html,.htm,.zip,.docx,.md,.txt"`，导致用户从首页「导入文件」时无法选择 PDF、Excel、PPT 或图片。

### 修改要求
1. **`static/index.html`（约第 850–865 行）**：
   - 将 `#file-input` 的 `accept` 更新为：
     `audio/*,video/*,.html,.htm,.zip,.pdf,.docx,.doc,.xlsx,.xls,.csv,.pptx,.md,.txt,.png,.jpg,.jpeg,.webp`
   - 同步更新导入弹窗副标题和拖拽区提示文案，明确列出支持 `PDF / Word / Excel / PPT / 图片`。
   - 同步更新首页「导入文件」快捷卡片描述文案（目前写的是 `音频 / HTML / Word / MD` → 改为 `音频 / HTML / Word / PDF / Excel`）。
2. **`static/app.js`（`onFilesPicked` 函数）**：
   - 确认选中 `.pdf` / `.xlsx` / `.xls` / `.csv` / `.pptx` / `.png` / `.jpg` / `.jpeg` / `.webp` 时正常进入 `importMode = 'existing'` 并提交至 `POST /api/meetings/import-existing`，且横幅提示准确反映文件类型（例如“已识别为办公文档 / PDF / 图片：将直接导入并支持纯文档阅读模式与全文检索”）。

### 验收标准
- 从首页点击「导入文件」可以正常选中并上传 `.pdf`、`.xlsx`、`.pptx`、`.png`，导入后自动进入纯文档阅读模式。

---

## Task 2 [P0]：在「模型配置与用量管理」弹窗增加直达 API Key 申请教程入口

### 问题现状
- 新用户首次打开工作台尚未配置 API Key 时，打开「模型配置与用量管理」弹窗（`#modal-config`）后缺少直达图文教程的入口。

### 修改要求
1. **`static/index.html`（约第 980–990 行，`for="cfg-apikey"` 所在 `.cfg-label-row`）**：
   - 在 `API Key` 标签行右侧增加一个轻量链接按钮：
     ```html
     <a class="cfg-adv-link" href="/static/manual.html?v=20261212-2#sec-apikey" target="_blank" rel="noopener" style="text-decoration:none;">
       🔑 免费领 2000 万 Tokens · 申请教程 ↗
     </a>
     ```
2. 样式保持与同弹窗右上角 `.cfg-adv-link` 一致，不破坏两栏布局与移动端换行。

### 验收标准
- 打开「模型配置与用量管理」弹窗，点击 `API Key` 行右侧链接可直接在新标签页定位到网页操作手册第二章（含 7 张操作原图与 Word 版下载按钮）。

---

## Task 3 [P1]：统一转写模式文案（清理残留的「离线 Whisper」旧文案）

### 问题现状
- 详情页重新转写按钮已切换为云端 AI 转写，但 `static/app.js` 中 `retranscribeCurrentMeeting()`（约第 5139 行起）及部分上传/录音状态提示仍残留「准备使用 large-v3-turbo 重新本地转写」「已开始使用离线 Whisper 重新转写」等旧文案，与实际云端转写行为不一致。

### 修改要求
1. **`static/app.js`**：
   - 检查 `retranscribeCurrentMeeting()` 中的 `stage` 与 `showToast` 提示，统一改为「正在使用云端 AI 重新转写，完成后自动刷新」。
   - 检查 `submitUpload()`、`onFilesPicked()` 中音频导入提示文案，避免误导为“纯本地离线 Whisper 耗时转写”（除非后端实际走本地 Whisper）。
2. **`static/index.html`**：
   - 检查录音设置弹窗（`#rec-settings-popover`）和导入弹窗（`#audio-import-opts`）里的转写引擎说明，确保与 `server.py` 当前默认云端转写策略一致。

### 验收标准
- 全文搜索 `static/app.js` 和 `static/index.html` 中用户可见字符串，不再出现与当前后端行为冲突的旧版转写提示。

---

## Task 4 [P1]：新增「全库一键备份（ZIP）」功能

### 背景
- 当前 `data/` 目录已积累 44 条记录（约 191 MB），包含会议音频、逐字稿、HTML 报告、文档、声纹库与分类配置，但缺少一键导出全库备份的入口。

### 修改要求
1. **后端 `server.py`**：
   - 新增路由 `GET /api/backup/export`：
     - 将 `DATA_DIR` 下的 `meetings/`、`categories.json`、`voiceprints.json`、`chats.json` 打包为标准 ZIP（**严禁**打包 `config.json`，避免泄露用户 API Key 明文；排除 `.DS_Store` 和临时缓存文件）。
     - 使用临时文件或流式响应返回，下载文件名格式为 `录音助手全库备份_YYYYMMDD_HHMM.zip`，响应完成后清理临时文件。
2. **前端 `static/index.html` + `static/app.js`**：
   - 在「模型配置与用量管理」弹窗的高级设置区（或左下角设置区域）增加一个 **📦 导出全库备份 (ZIP)** 按钮（附简短说明：“打包全部会议、文档与声纹库，不含 API Key”）。
   - 点击后触发下载并给出 Toast 提示（“正在打包全库数据，请稍候...”）。

### 验收标准
- 调用 `GET /api/backup/export` 返回 HTTP 200 且为合法 ZIP 文件；解压后包含 `meetings/`、`categories.json`、`voiceprints.json`，且确认**不包含** `config.json`。

---

## Task 5 [P2]：清理废弃的旧版内置 Wiki 代码与冗余备份文件

### 背景
- 「操作指南」已改为直接跳转独立网页 `/static/manual.html`，原内置单页 Wiki 约 39 KB 死代码已完全不会触发。
- 项目根目录存在一份多余的 Word 副本 `申请智谱API_Key操作手册.docx`（5.7 MB），与 `static/申请智谱API_Key操作手册.docx` 重复。

### 修改要求
1. **`static/index.html`**：
   - 删除 `<section id="view-guide" class="guide-shell hidden">...</section>` 整块代码（约第 802 行起）。
2. **`static/app.js`**：
   - 删除 `const GUIDE_SECTIONS = [...]`（约第 6519 行起）以及不再调用的 `filterGuideTree`、`renderGuideTree`、`renderGuideArticle`、`guideJumpTo` 等旧 Wiki 辅助函数。
   - **保留** `function showUserGuide(sectionId)`（直接打开 `/static/manual.html`）。
   - 从 `_hideAllMainViews()` 的数组里移除 `'view-guide'` 和 `'nav-guide'`（或仅保留无副作用清理）。
3. **`static/styles.css`**：
   - 删除第 2900–3458 行之间不再使用的 `.guide-*` 样式规则（约 92 条，11.3 KB）。
4. **删除冗余文件**：
   - 删除 `/Users/longxiang/.gemini/users/user1/meeting-workbench/申请智谱API_Key操作手册.docx`（**保留** `static/申请智谱API_Key操作手册.docx` 与 `static/manual_assets/`）。
5. **打包分发注意事项（写入 `build_app.py` 或打包忽略清单）**：
   - 若后续打包分发给同事，确保排除 `models/`（1.54 GB）与 `data/`（191 MB），防止安装包体积膨胀。

### 验收标准
- 前端所有交互正常，点击左上角 `?` 和左侧「操作指南」仍能正常在新标签页打开 `/static/manual.html`。
- `static/app.js`、`static/styles.css` 体积显著减少，无未定义函数引用或控制台报错。

---

## 最终自动化校验命令（Antigravity 完成修改后必跑）

```bash
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd /Users/longxiang/.gemini/users/user1/meeting-workbench

# 1. 前端 JS 语法检查
node --check static/app.js

# 2. 后端 Python 语法检查
/Users/longxiang/.gemini/users/user1/meeting-tools-venv/bin/python -m py_compile server.py

# 3. 核心路由回归测试（含新备份接口与网页手册）
/Users/longxiang/.gemini/users/user1/meeting-tools-venv/bin/python - <<'PY'
import zipfile, io
from fastapi.testclient import TestClient
import server

client = TestClient(server.app)
assert client.get("/").status_code == 200
assert client.get("/static/manual.html").status_code == 200
assert client.get("/static/%E7%94%B3%E8%AF%B7%E6%99%BA%E8%B0%B1API_Key%E6%93%8D%E4%BD%9C%E6%89%8B%E5%86%8C.docx").status_code == 200
assert client.get("/api/meetings").status_code == 200

rb = client.get("/api/backup/export")
assert rb.status_code == 200
with zipfile.ZipFile(io.BytesIO(rb.content)) as zf:
    names = zf.namelist()
    assert not any("config.json" in n for n in names), "config.json must not be exported!"
    print("Backup ZIP verified, entries:", len(names))
print("ALL CHECKS PASSED")
PY
```
