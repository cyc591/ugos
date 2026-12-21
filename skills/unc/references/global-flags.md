# 全局参数

所有命令继承以下全局参数：

| Flag | 用途 |
|------|------|
| `--client-id` | 覆盖 OAuth client ID（UGreen NAS App ID） |
| `--client-secret` | 覆盖 OAuth client secret（UGreen NAS App Secret） |
| `--debug` | 启用调试日志 |
| `--dry-run` | 优先服务端预演，否则本地预览，不执行实际变更 |
| `-f`, `--format` | 输出格式：`json` \| `table` \| `raw`（默认 `json`） |
| `-o`, `--output` | 将输出写入文件 |
| `--server-url` | 覆盖 NAS 地址（优先于 `UNC_NAS_URL` 与 auth.json） |
| `--timeout` | HTTP 请求超时（秒，默认 30） |
| `--token` | 覆盖已配置的 API token |
| `-v`, `--verbose` | 详细日志 |
| `-y`, `--yes` | 满足指定命令的确认门禁；普通查询无需添加，不表示写操作或提升权限 |

`--yes` 是全局参数，能被所有命令识别；是否强制要求它由各命令的确认门禁决定。
不能简单按读写分类：部分写操作（如 `file cp`、`file mkdir`、`download create`）不强制要求，
只读的 `storage disk smart` 因敏感诊断信息要求确认。完整范围见 [SKILL.md](../SKILL.md#--yes-的使用范围)。
`--dry-run` 无需 `--yes`。支持服务端预演的文件请求需要登录并联网；不支持的请求及本地操作使用本地预览。
JSON 输出含 `dry_run: true`；仅明确的方法或流能力缺失会回退本地计划并标注 warnings；权限、网络及普通业务失败直接报错。

## 命令组作用域参数

以下参数只在 `unc file` 与 `unc search` 两个命令组内可用，不是全局参数：

| Flag | 命令组 | 用途 |
|------|------|------|
| `--stream-timeout` | `unc file` | `file ls` / `file find` / `file du` / `file upload` / `file download` / Tag 流式命令（`tag filter`、`tag file list`）的超时秒数，0 表示不限（`--timeout` 只作用于一元请求） |
| `--stream-timeout` | `unc search` | `search title` 的超时秒数，0 表示不限；超时会断开流，服务端随即取消任务（已搜到的结果保留） |

## WorkBuddy 本地连接器

安装器优先更新 WorkBuddy 5.7.7 的 plugin 格式市场，兼容旧缓存，默认不安装 Skill。用户明确要求安装或恢复本地连接器时，可使用 `unc plugin install workbuddy --yes`、`unc plugin uninstall workbuddy --yes`。
先启动 WorkBuddy 下载市场缓存，再完全退出；可先用 `--dry-run` 预览。
这是本地调试模式，会暂停整个连接器市场的在线更新，操作前需向用户说明这一影响。
安装只注册连接器并写入正式配置，不调用 Skill setup 或改动已有 Skill；本机 unc 缺失或版本过低时，用户点「连接」后由 WorkBuddy 从线上安装 unc 与 Skill。恢复保留二进制、登录凭据和 Skill。
如用户需要安装 Skill，单独执行 `unc skill setup --target workbuddy --yes`。
没有此命令的旧客户端先安装新版。正常 NAS 登录或连接故障不应自动触发本地连接器安装。

## 安装与升级环境

`UNC_ENV` 只接受 `prod|dev|test`；安装默认生产。`dev` 使用私有 OSS 并需 AK/SK，`test` 使用匿名测试源 `https://file-cn-test.ugnas.com/nas-cli`。
它只选择安装与升级来源；`make release` / `make upload-oss` 固定发布私有桶 `ugreen-pro-test-private/nas-cli`，生产桶只用于下载。
生产与测试 API 直接返回单个最新版本对象，`upgrade --list` 只显示这一版；指定其他版本依赖同一 CDN 的 `{tag}/release.json`，缺失或版本不一致时失败。
生产版本元数据来自 `https://api.ugnas.com/api/system/v1/sa/unc/releases/latest`，产物从 `https://file1-cn.ugnas.com/nas-cli` 下载；测试版本元数据来自 `https://api-test1.ugnas.com/api/system/v1/sa/unc/releases/latest`，产物从测试 CDN 下载；两个 CDN 都不要求存放 `releases.json`。
成功安装后 `~/.unc/release-source.json` 保存环境和地址，不保存凭据；升级沿用来源，读取旧 `release-env` 时按原环境名迁移并删除。
显式环境可临时覆盖；`UNC_UPGRADE_URL` 是未指定环境时生效的自定义公开根。
仅安装 Skill 不改变二进制来源；离线包无法推断来源，测试环境离线安装也要显式指定 `UNC_ENV=test`。
生产和测试环境安装、升级无需 AK/SK，且不发送凭据；开发环境安装、升级读取当前进程的 `UNC_OSS_ACCESS_KEY_ID`、`UNC_OSS_ACCESS_KEY_SECRET` 为固定 OSS 地址签名。
缺凭据、清单缺失或来源不可达时明确失败，不自动换源。更新安装器与 CLI 发布后生效；具体下载和执行命令见仓库 `docs/installation.md`。
