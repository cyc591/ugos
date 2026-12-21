# 绿联 NAS 排查工具与经验归档

私有仓库。包含硬盘休眠排查桌面工具源码、UGOS/UGOS Pro 故障诊断经验、工作日志、工单与证据图片。

> 注意：本仓库含客户昵称、IP、工单细节等敏感信息，务必保持 **Private**。

## 目录结构

```
tool/       硬盘休眠排查工具源码（pywebview + paramiko）
  ├─ main.py            启动入口
  ├─ core/              SSH 连接、API 桥接、配置（密码不落盘）
  ├─ web/               界面（HTML/CSS/JS）
  ├─ scripts/           6 个诊断 shell 脚本（在 NAS 上以 root 只读执行）
  ├─ build.spec         PyInstaller 打包配置
  └─ build.bat          双击重新打包 exe
exe/        已打包的 exe 成品 + 说明文档
worklog/    工作日志（2026-09 ~ 2026-12），按日期记录每个案例的结论与证据
skills/     排查技能文件（ugreen-diag-analysis / ugos-pro-support 等）
tickets/    工单归档
evidence/   日志证据标注图片 + 生成脚本
```

## 工具功能

1. **休眠状态一览** — 用 `hdparm -C` 判断每块盘真实休眠状态，列出最近休眠/唤醒时间与唤醒次数
2. **找不休眠元凶** — 10 秒进程 IO 采样 + fuser + lsof，定位占用存储池的进程与文件
3. **抓唤醒现场** — 驻留监听 Wakeup 事件，抓唤醒瞬间占用该盘的进程 IO 增量与打开的文件
4. **强制休眠** — `hdparm -y` 让机械盘立即休眠，方便强制休眠后复现抓取

连接方式：NAS 管理员账号 + 密码，工具自动 `sudo -i` 提权（免密/需密码均支持）。所有临时文件在 NAS 的 `/tmp`，重启自动清除，不落盘到客户硬盘。

## 换电脑后怎么恢复

### 1. 恢复工具源码
```bash
cd tool
pip install pywebview paramiko PyInstaller
python main.py          # 源码运行
# 或双击 build.bat 重新打包 exe（需要 Python 3.10+）
```

### 2. 恢复工作日志与技能
把 `worklog/` 里的 `*.md` 放到新电脑的 WorkBuddy 工作区 `.workbuddy/memory/`，
把 `skills/` 整个目录放到 `~/.workbuddy/skills/`。

### 3. 推送更新
修改代码或日志后：
```bash
git add .
git commit -m "更新说明"
git push
```

## 重建仓库（如果本地没有）

```bash
# 在 GitHub 网页端先创建一个 PRIVATE 仓库，例如 ugreen-nas-toolkit，然后：
git init
git remote add origin https://github.com/<你的账号>/ugreen-nas-toolkit.git
git add .
git commit -m "initial import"
git branch -M main
git push -u origin main
```
