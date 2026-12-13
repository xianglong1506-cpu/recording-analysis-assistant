# 「录音分析助手」桌面端发版与自动更新指南

## 一、核心设计（为什么更新不会丢数据）
- **程序本体**：安装后的桌面 App 只包含前端页面与轻量 Python Sidecar（以及 1 条脱敏演示记录）。
- **个人数据**：同事自己的录音、逐字稿、文档、声纹库与 API Key 永远存储在系统独立目录：
  - 系统用户应用数据目录（`com.recording.analysis.assistant`）
  - 可在 App 内「模型配置 → 高级设置 → 打开数据目录」一键直达。

---

## 二、首次配置推送通道（仅需 1 次）

1. **创建 GitHub 仓库**（建议公开仓库，免费高速且无需同事配置 Token），将本项目推送上去（注意 `.gitignore` 必须忽略 `data/`、`models/`、`desktop/src-tauri/target/`）。
2. **填入更新清单地址**：打开 `desktop/src-tauri/tauri.conf.json`，把 `plugins.updater.endpoints` 中的 `YOUR_GITHUB_OWNER/YOUR_REPO_NAME` 替换为你的真实仓库名，例如：
   ```json
   "https://github.com/zhangsan/recording-assistant/releases/latest/download/latest.json"
   ```
3. **配置签名私钥到 GitHub Secrets**：
   - 本机已生成 Ed25519 密钥对，私钥位于 `~/.tauri/recording-assistant.key`（公钥已自动写入 `tauri.conf.json`）。
   - 在 GitHub 仓库 `Settings → Secrets and variables → Actions` 新增：
     - `TAURI_SIGNING_PRIVATE_KEY`：粘贴 `~/.tauri/recording-assistant.key` 的完整内容。
     - `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`：留空（生成时未设密码）。

---

## 三、日常如何给同事推送新版本
1. 更新版本号：将 `desktop/src-tauri/tauri.conf.json`、`desktop/package.json`、`desktop/src-tauri/Cargo.toml` 及 `server.py` (`APP_VERSION`) 中的版本号同步改为新版（如 `1.0.1`）。
2. 打标签并推送：
   ```bash
   git add .
   git commit -m "release: v1.0.1"
   git tag v1.0.1
   git push origin main --tags
   ```
3. GitHub Actions 将在约 5–8 分钟内自动完成双端构建并更新 `latest.json`。同事打开「录音分析助手」即可收到更新弹窗，点一下 **「立即更新并重启」** 即可完成升级！
