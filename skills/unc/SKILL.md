---
name: ugreen-nas-cli
description: UGreen NAS CLI — 通过 unc 命令管理 UGreen NAS：file 操作文件、标签、目录配额与从 NAS 下载文件到本机，docker 查询与管理容器/镜像/Compose 项目，download 创建、列出、查询、暂停/继续/重试/移除下载任务，storage 查询磁盘、存储池、存储卷与 SMART 信息，app 查询、搜索、安装、更新、卸载与启停应用中心的应用，search 用全局搜索按文件名查找文件与目录，ctl 查询用户与群组、创建用户、追加群组成员、查看硬件电源配置与系统版本，network 查询网关、DNS、代理与网卡连接，taskmgr 查看 CPU/GPU/内存/网络/硬盘实时负载与服务、进程的资源占用；均走 protobuf 开放 CLI 通道。
cli_version: ">=0.1.0"
---

# UGreen NAS CLI Skill

通过 `unc` 命令管理 UGreen NAS：文件与标签（`file`）、Docker 套件（`docker`）、
下载中心（`download`）、存储管理（`storage`）、应用中心（`app`）、全局搜索（`search`）、
控制面板（`ctl`）、网络配置（`network`）、任务管理器（`taskmgr`）。

**flag** 以当前命令帮助为准（如 `--min-size`、`--on-conflict`），不要从 protobuf 字段名推导参数。
同名参数也须按子命令解释：`touch/mkdir --mode` 是八进制权限，`tee --mode` 是写入模式枚举。

## 适用场景

用户要对**自己的绿联 NAS（UGreen NAS / 绿联云）**做以下事情时使用本 Skill：

| 用户请求 | 能力 | 命令 |
|---|---|---|
| 查找、浏览、读写、复制、移动、删除 NAS 上的文件；打标签；查容量、权限、目录配额；在本机与 NAS 之间上传、下载文件 | 完整 | `unc file …` |
| 查看容器、镜像、Compose 项目与日志；启停容器、拉取镜像、重建应用、部署 / 启停 / 删除 Compose 项目 | 查询 + 写操作 | `unc docker …` |
| 让 NAS 下载一个链接、查看有哪些任务和进度，暂停 / 继续 / 重试 / 移除下载任务 | 完整 | `unc download …` |
| 查看、搜索 NAS 上的应用，安装、更新、卸载、启动、停止应用 | 查询 + 写操作 | `unc app …` |
| 按文件名在 NAS 上找文件 / 文件夹（可按类型、后缀、大小、时间、标签筛选，结果可排序分页） | 查询 | `unc search …` |
| 查看硬盘健康与温度、存储池与 RAID 级别、存储卷容量与状态 | 只读查询 | `unc storage …` |
| 查看用户与群组、创建用户、把用户加进群组；查看风扇 / 蜂鸣器 / CPU / LED / 电源 / UPS 配置、系统版本与更新状态 | 查询 + 两个写操作 | `unc ctl …` |
| 查看 NAS 的 IP、网卡连接、网关、DNS、代理设置 | 只读查询 | `unc network …` |
| NAS 卡不卡、CPU / 内存 / 网络 / 硬盘负载、哪个服务或进程占资源 | 只读查询（旧版任务管理器上不可用） | `unc taskmgr …` |
| NAS 连不上、某功能不可用、想知道支持哪些功能 | 诊断 | `unc doctor` |

## 严格禁止 (NEVER DO)

- 不要使用 `unc` 以外的方式操作（禁止 curl、HTTP API、浏览器）
- 不要编造 ID、路径等标识符，必须从命令返回中提取
- 不要猜测字段名/参数值，操作前必须先查询确认
- **不要接触令牌**：不读取、不输出、不复制 `~/.unc/auth.json` 里的 token，不把令牌写进文件或回复；
在 WorkBuddy 中也不要向用户索要令牌（授权只在连接器面板完成）
- **不要执行 `unc auth export`**：导出文件含明文令牌。仅当用户明确要求把凭证迁移到另一台机器时，
先说明「导出文件里有明文令牌」并取得确认；导出后提醒用户妥善保管、用完删除
- 不要擅自扩大操作范围：用户说一个文件就只动这一个，不要自行加递归、通配或批量
- **不要修改本 Skill 的文件**（`SKILL.md` 与 `references/` 下的文档）：它们随 `unc` 安装和升级整体覆盖，改了也会丢。
发现说明有误或缺漏时，按实际可用的命令完成任务，并把问题告诉用户



## 严格要求 (MUST DO)

- 需要解析输出时必须加 `--format json`（这是默认值，但显式写出更稳）；
只有把结果直接展示给用户时才用 `--format table`，不要拿 table 输出去做解析
- 危险操作必须在用户明确授权的范围内执行；命令要求确认门禁时加 `--yes`，已有授权无需重复询问。
  `--yes` 的具体范围见下文，不要给普通查询统一添加此参数，也不要把它当作写操作标志
- 命令合法性不确定时，先运行 `unc <path> --help` 查证
- 全局参数说明见 [global-flags.md](./references/global-flags.md)
- **业务命令前必须先确认已登录**；未登录时按 `auth status` 输出里的 `hint` 引导（见「业务命令执行前检查」），不要直接调用业务命令
- **业务命令统一使用缓存认证**；不要手写 token，也不要让用户重复提供 NAS 地址/用户名
- **NAS 地址只用 `https://`**；CLI 拒绝 `http://`，不要尝试改成 http 绕过证书或连接问题
- **不得代替用户接受证书风险**：不要自行加 `--insecure` 或设置 `UNC_NAS_INSECURE`。遇到「NAS 证书未通过校验」
「无法确认 … 是否为你的 NAS」时，把报错原文和目标地址转告用户，说明继续连接可能存在风险；
只有用户明确确认这是自己的 NAS 后，才可带 `--insecure` 重新执行 `auth login`
- **文件路径从共享文件夹开始**：不知道路径时先 `unc file ls`（个人文件夹）或 `unc file ls-root --root shared`（可访问的共享文件夹），
  再用返回的路径。`/volume1` 这类卷根不是共享文件夹，`ls` / `stat` / `find` 它都会报权限类错误，这不是故障。详见 [file.md](./references/products/file.md#路径从共享文件夹开始)
- `file mv` 跨目录移动时 `DST` **必须是目标目录**，禁止传完整目标文件路径；同目录重命名时，`DST` 只能是纯文件名。详细规则见 [file.md](./references/products/file.md#file-mv-目标参数规则)
- `file touch` 创建文件和 `file mkdir` 创建目录的 `--mode` 是**数字八进制权限**（如 `0644`、`0755`）
- `file tee --mode` 是**写入模式枚举**：`write`（默认，覆盖）、`append`（追加）、`patch`（按 `--offset` 写入），不是权限值，不能传 `0644`
- `file` 的 `PATH...` 命令输出恒为 `items[]`，取值写 `.items[0].data`，不要写 `.data`
- `file` 的 int64/uint64 字段渲染成 **JSON 字符串**（`"size": "1024"`），比较前需 `tonumber`



## 认证与 Token 使用

登录成功后，认证信息缓存在 `~/.unc/auth.json`，后续所有业务命令（如 `file` 等）都从这里读取：


| 字段            | 用途                               |
| ------------- | -------------------------------- |
| `server_url`  | NAS 完整地址，如 `https://NAS-IP:9443` |
| `host`        | 当前实际访问域名或 IP；UGLink 节点变化后可能需要刷新 |
| `uglink_id`   | 使用任一种 UGLink 地址登录时保存的稳定 UGLink ID |
| `username`    | 登录用户名                            |
| `token`       | API 访问令牌                         |
| `expire_time` | token 有效期（秒）                     |




### Token 获取优先级

1. 全局参数 `--token` / `--server-url`（临时覆盖，优先级最高）
2. 环境变量 `UNC_NAS_TOKEN` / `UNC_NAS_URL`（Agent 运行环境常走这条）
3. 缓存文件 `~/.unc/auth.json`（默认方式）

`unc auth status --format json` 的 `source` 字段会说明每一项实际来自哪里。
排查「明明重新登录了却还是旧凭据」时先看它，`source.file_conflict` 为 true
表示 `auth.json` 里的 token 被更高优先级的来源覆盖了。

### 业务命令执行前检查

每次执行非 `auth` 业务命令前，按以下顺序处理：

1. `unc auth status --format json` 检查 `authenticated` 是否为 `true`
2. 若未登录且输出里**有 `hint`**（例如运行在 WorkBuddy 中）→ 把 `hint` 转告用户：在连接器面板点「连接」
   完成授权后再试。**不要向用户要令牌，也不要执行 `unc auth login`**
3. 若未登录且**没有 `hint`** → 向用户要 NAS 地址与 token，**地址原样传给 `--host`**（见下）
4. 若已登录 → 直接执行业务命令，CLI 自动从缓存注入 token 和 NAS 地址

```bash
# 标准前置检查
unc auth status --format json

# 未登录时（只需要地址和 token，不需要账号）
unc auth login --host https://NAS-IP:9443 --token 'ugpoa_v1.***'

# 远程访问：用户浏览器地址栏里的 UGLink 门户地址，原样传即可
unc auth login --host https://ug.link/your-id --token 'ugpoa_v1.***'

# 只知道 UGLink ID（没有完整 URL）时
unc auth login --uglink-id your-id --token 'ugpoa_v1.***'

# 已登录后执行业务命令（token 自动来自缓存）
unc file ls --format json
```

#### 地址原样传，不要替用户换算

`--host` 认三种写法，用户给哪种就传哪种：

| 用户说的地址 | 直接传 |
|---|---|
| `192.168.1.10:9443` / `https://192.168.1.10:9443` | `--host https://192.168.1.10:9443`（IP 必须带端口） |
| `https://ug.link/clancyliang` | `--host https://ug.link/clancyliang` |
| `https://clancyliang.cn9.ug.link` | `--host https://clancyliang.cn9.ug.link` |

**不要**把 `https://ug.link/clancyliang` 手工拆成 `--uglink-id clancyliang` 再传——
没必要，而且拆错了反而出错。`--uglink-id` 同样接受整条门户地址，两个参数等价。

三种写法里后两种都会把 `uglink_id` 存进 auth.json，之后中继节点迁移可以
`unc auth refresh-host` 直接修复。

**只有裸的 `ug.link` 不行**（没带 ID）：那是跳转域名，不指向任何一台 NAS。
CLI 会报「缺少 UGLink ID」，这时向用户要完整地址或 UGLink ID，不要自己猜一个。



### 业务命令约定

- 不要要求用户再次输入 token；默认使用缓存 token
- 不要拼接 curl/HTTP 请求；统一通过 `unc <product> ...` 调用
- 若报 `Unauthenticated (HTTP 401)`（提示 `invalid bearer token`）→ 令牌已失效或被停用。
在 WorkBuddy 中请用户在连接器面板「断开」后重新「连接」；其它环境提示用户执行
`unc auth login --host <nas> --token <token> --force` 重新登录
- 仅在用户明确要求临时切换账号/令牌时，才使用全局 `--token` 覆盖缓存



## 信息补充

缺少必要信息时**先问用户，不要猜**：

- **操作对象**：要动哪个文件 / 目录 / 容器 / Compose 项目？不确定路径时先用 `file ls`、`file find`
  查出候选，列给用户选，不要自己挑一个
- **目标位置**：复制、移动、下载保存到哪里？
- **写操作的参数**：`docker rebuild` 的 `app_id` / 路径 / 参数、`compose up` 的项目路径与 compose 文件，
  查询命令里都查不到，只能向用户要。`app install` 的安装参数 key 在 `unc app get <APP_ID>` 的
  `install_parameters` 里，值仍要问用户
- **要装 / 卸哪个应用**：先 `unc app search <关键词>` 查出应用 ID 列给用户确认，不要凭名字猜 ID
- **有多台 NAS 或多个同名对象**时，先确认是哪一个

## --yes 的使用范围

`-y/--yes` 是全局确认参数，所有命令都能识别，但只有设置确认门禁的命令才使用它。
它不启用写入、不提升权限，也不代表用户已经授权。普通只读查询无需加 `--yes`。

哪些命令真实执行时必须加 `--yes`，以[重要操作](#重要操作)表的「CLI 强制要求 `--yes`」列为准。
表外的写操作（如 `file touch`、`file mkdir`、`file recover-recycle`、`file tag add`、`file tag file add`）CLI 不强制要求 `--yes`。
`plugin install workbuddy` / `plugin uninstall workbuddy` 默认交互确认，自动化执行时加 `--yes`。

不要因写操作没有 CLI 门禁就跳过授权或影响检查；也不要把添加 `--yes` 当作完成这些检查。
`--dry-run` 不需要 `--yes`：支持服务端预演的文件请求会登录并联网，其余操作使用本地预览。服务端明确声明方法或流不支持时回退本地计划并标注 warnings；权限、网络及普通业务失败直接报错，预演通过不保证真实执行成功。

## 重要操作

以下操作涉及删除、覆盖、服务状态变更或敏感信息。**先加 `--dry-run` 预览，核对对象、数量、
是否覆盖和是否可恢复；在用户明确授权的范围内执行，仅对要求确认门禁的命令添加 `--yes`**。
已有授权无需重复询问；超出授权范围的影响先向用户说明并取得同意：

| 命令 | 风险 | CLI 强制要求 `--yes` |
|---|---|---|
| `file mkdir-share` | 创建持久共享注册项；CLI 没有注销接口，删除需 NAS 共享文件夹管理界面，不能用 `file rm` 撤销 | 是 |
| `file rm` | 默认移入回收站；`--permanent` 永久删除，需明确覆盖永久删除的用户授权 | 是 |
| `file mv` / `file tee` | 移动或覆盖已有文件 | 是 |
| `file cp --on-conflict replace` | 覆盖已有文件 | 否，仍需覆盖操作的用户授权 |
| `file upload --on-conflict replace` | 用本机文件覆盖 NAS 上的已有文件，原内容丢失 | 是 |
| `file quota set` | 配额立即生效，超出配额的写入会失败 | 是 |
| `file tag delete` / `file tag file delete` | 删除标签或文件标签关联 | 是 |
| `docker rebuild`、`docker compose up` | 重建 / 部署应用，参数只能来自用户 | 是 |
| `docker start` / `stop` / `restart` | 启停容器，停止或重启会中断服务 | 是 |
| `docker compose start/stop/restart/delete` | 改变服务状态；停止或重启会中断服务，删除不可逆 | 是 |
| `download create` | 让 NAS 去下载：先核对 URL 与保存目录（建错可用 `download rm` 移除任务） | 否，仍需下载任务的用户授权 |
| `download rm` | 移除任务记录，不可恢复（已下载文件保留）；`--all` 作用于全部任务 | 是 |
| `download pause` / `resume` / `retry` 带 `--all` | 作用于全部任务 | 否，必须是用户明确要求 |
| `app install` / `update` / `uninstall` | 安装、更新或卸载应用；`uninstall --clean` 同时删除应用数据，不可恢复 | 是 |
| `app start` / `stop` | 启停应用，`stop` 会中断其服务 | 是 |
| `storage disk smart` | 只读，但输出型号、序列号与完整健康详情等敏感诊断数据 | 是 |
| `ctl user create` | 新建账号；`--role admin` 是管理员账号。密码只能 `--password-stdin` 传入，不要复述 | 是 |
| `ctl group add-member` | 向用户自建的群组追加成员；内置的 admin / users / ughomeusers 不能加（CLI 本地拒绝），需用户先在「控制面板 → 用户管理 → 用户组」新建 | 是 |

执行失败后**不要自动重试写操作**，先查询当前状态再决定，避免重复创建或重复修改。
`app install` / `update` / `uninstall` 尤其如此：协议没有幂等键，断开也不会取消已开始的操作，
超时或断线后先 `unc app status <APP_ID>` 复核再决定。

## 结果判断

- **共享注册与文件路径是两个对象**：CLI 没有删除共享注册项的命令，不得把 `file rm` 当作
  `mkdir-share` 的撤销方式，也不得把路径消失解释成共享已注销。创建前告知这个边界，清理共享使用 NAS 管理界面。
- `file rm` 在执行前分页查询当前用户可见共享注册项，拒绝删除共享根目录及其祖先；查询不完整或无权限时不发送删除。
  真实删除只在回执完成且 `Stat` 确认路径不存在后报告成功；核实失败返回 `success: false`，但删除请求可能已经执行，
  必须先查当前状态，禁止因结果失败直接重试。预检依赖共享列表读取权限，验证依赖 `Stat` 权限。
- **看 `success`，不要只看退出码**。多路径命令（`file rm a b c` 等）逐项看 `items[].success`：
  部分失败时整体退出码非 0，但成功的项已经生效。向用户分别报告成功与失败的路径，**只对失败项**决定下一步，
  不要把整条命令重跑一遍
- **异步操作不等于已完成**：`docker compose start/stop/restart/delete` 只回执「已受理」，要轮询
  `docker compose ls` 看状态；`docker pull` 之后用 `docker images` 确认镜像出现；`download create` /
  `resume` / `retry` 之后轮询 `download status` 到 `COMPLETED` / `FAILED`。`app install/update/uninstall`
  返回时每个应用已有终态，按 `items[]` 报告即可；报「没有收到终态」的应用要用 `app status` 确认。
  未确认完成前只能说「已提交」，不能说「已完成」
- `--dry-run` 的输出只是预览，不代表已执行
- 不要编造结果：命令没返回的字段、没执行的步骤，不能写进给用户的答复

## 异常处理

| 现象 | 处理 |
|---|---|
| `authenticated` 为 `false` | 按上文「业务命令执行前检查」：有 `hint` 按 `hint` 引导，没有才向用户要地址与令牌 |
| `Unauthenticated (HTTP 401)` | 令牌失效或被停用，按「业务命令约定」引导重新连接 / 登录 |
| `PermissionDenied`（HTTP 403），报错说访问令牌未授权该方法 | 令牌没有这个方法的权限：把报错里的方法名转告用户，请他在 NAS 上**新建**一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限改不了）；不要换命令绕过 |
| 报错说「该方法在当前 NAS 上不可用」且 `error_detail.subtype` 为 `compat_method_not_provided` | 这台 NAS 没有向开放 CLI 开放这个方法：重试、重新登录、换令牌都没用，直接告诉用户这项功能在这台 NAS 上用不了 |
| 报错说「…在当前 NAS 上不可用：未安装、已安装但未运行、版本过旧…」（`signal` 为 `gateway_app_not_available`） | 对应套件没装、没运行、版本过旧或没注册：请用户在应用中心确认并检查更新，不要重试 |
| 「NAS 证书未通过校验」「无法确认 … 是否为你的 NAS」 | 证书风险，只能由用户决定是否继续（见「严格要求」），不要自行加 `--insecure` |
| DNS 失败、连接超时、连接被拒绝 | 先按「UGLink host 失效处理」；仍不通时请用户检查 NAS 是否开机、网络与地址 |
| 用户说在连接器面板连接失败、想知道原因 | `unc auth log --lines 50` 查看连接日志，把相关的失败原因转述给用户 |
| 「未启用开放 CLI 通道」「该方法在当前 NAS 上不可用」 | 停止重试，跑 `unc doctor` 后按报告告知用户 |
| `Code(1008)`、`Code(1005)` 等「应用中心业务码」 | 错误信息括号里已写明含义（1008 需要管理员、7022/7026–7031 应用正忙等），按含义转告用户；不要立刻重试 |
| 部分路径失败 | 见「结果判断」，只处理失败项 |
| `unc: command not found` | 本会话的 PATH 还没包含安装目录：改用完整路径 `$HOME/.local/bin/unc`（Windows 为 `%USERPROFILE%\.local\bin\unc.exe`），并提示用户重启 WorkBuddy 等宿主 |

## 使用示例

示例中的地址与令牌均为占位符。

| 用户说 | 做法 |
|---|---|
| 「看看我 NAS 个人文件夹里有什么」 | `unc auth status --format json` → 已登录 → `unc file ls --format json` |
| 「把 /volume1/inbox/photo.jpg 挪到 /volume1/archive」 | `unc file mv /volume1/inbox/photo.jpg /volume1/archive --dry-run` → 向用户确认 → 加 `--yes` 执行 → `unc file ls /volume1/archive` 核对 |
| 「删掉 /volume1/tmp 下的 a.log 和 b.log」 | `unc file rm /volume1/tmp/a.log /volume1/tmp/b.log --dry-run` → 确认 → `--yes` → 按 `items[]` 分别报告结果 |
| 「现在跑着哪些容器？」 | `unc docker ps --format json` |
| 「某个容器占多少资源 / 开了哪些端口」 | `unc docker ps --name <名称> --format json`，不要用 `docker stats` |
| 「我的硬盘还好吗？还剩多少空间？」 | `unc storage disk ls --format json` 看 `status` 与温度 → `unc storage pool ls --format json` 查缺盘 → `unc storage volume ls --format json` 算剩余空间 |
| 「帮我下载这个 ISO」 | 核对 URL、保存目录与已有授权 → `unc download create '<URL>' --format json` → 记下 `task_id` → 定期 `unc download status <task_id>` |
| 「把这个本地文件传到 NAS 的 docs 目录」 | `unc file upload ./file /volume1/docs/ --format json` → 看 `data.stat.path` 报告最终文件名（同名时默认自动改名）；要覆盖须先向用户确认再加 `--on-conflict replace --yes` |
| 「给 alice 开这个目录的读写权限」 | 告诉用户 CLI 不提供修改 ACL 的命令（`setfacl` 风险过高已移除），请在 NAS 文件管理界面设置 |
| 「NAS 上那个合同 pdf 在哪」 | `unc search title 合同 --path /volume1 -R --suffix pdf --format json` → 从 `data.results.ordered_items[].file_path` 取路径（`search results` 翻页时是 `data.ordered_items[]`） |
| 「NAS 怎么这么卡」 | `unc taskmgr overview --format json` → 哪项高就 `unc taskmgr process ls --sort cpu --top 10 --format json`（或 `--sort mem`）→ 报告占用最高的几个；报「不可用」时告诉用户当前任务管理器版本不支持，请在 NAS 界面查看 |
| 「NAS 现在 IP 是多少」 | `unc network iface ls --format json` → 取 `connection` 为 `CONNECT_STATUS_CONNECTED` 且 `ipv4.ip_addr` 非空的网卡 |
| 「把 bob 加进 family 群组」 | `unc ctl group ls --format json` 找到 family 取 gid（列表里没有就请用户到「控制面板 → 用户管理 → 用户组」新建）→ `unc ctl user ls --name bob --format json` 取 uid → `unc ctl group add-member <GID> <UID>:bob --dry-run` → 确认 → `--yes` → `group ls` 核对 |
| 「给我同事开个账号 bob」 | 问清角色与群组 → `printf '%s' "$PW" \| unc ctl user create bob --password-stdin --dry-run` → 确认 → 加 `--yes` → `unc ctl user ls --name bob` 核对 |
| 「帮我装个 Jellyfin」 | `unc app search jellyfin --format json` → 把应用 ID 给用户确认 → 问清安装卷 → `unc app install <APP_ID> --path <卷> --dry-run` → 同意后 `--yes --format json` → 按 `items[]` 报告结果 |
| 未连接时「列一下我的文件」 | `unc auth status` 返回 `hint` → 转告用户去连接器面板点「连接」，完成后再列 |

## 认证命令


| 命令            | 用途                                              |
| ------------- | ----------------------------------------------- |
| `auth login`  | 用开放平台 token 与 NAS 建立会话，写入 `~/.unc/auth.json` 缓存 |
| `auth refresh-host` | 根据 auth.json 中保存的 UGLink ID 重新解析并更新 host |
| `auth status` | 查看登录状态                                          |
| `auth log`    | 查看连接日志（WorkBuddy 登录失败的原始原因），`--lines N` 控制行数 |
| `auth logout` | 清除认证信息                                          |
| `auth reset`  | 重置本地 token                                      |
| `auth export` | 导出可迁移认证包                                        |
| `auth import` | 导入认证包                                           |


登录只接受**开放平台 token**（`ugpoa_v1.` 开头）——默认的 `unc file` 走 opencli 网关，
网关只认这类 token。**不需要填账号**：登录时会校验 token 并从中推导用户名与 user_id。

```bash
unc auth login                                                          # 输入 1 或 2 选择地址类型；默认为 1（IP/域名）
unc auth login --host https://NAS-IP:9443 --token 'ugpoa_v1.***' --format json
unc auth login --host https://ug.link/your-id --token 'ugpoa_v1.***' --format json
unc auth login --uglink-id your-id --token 'ugpoa_v1.***' --format json
unc auth status --format json
```

本地 IP 地址必须显式提供端口；`ug.link` 等 HTTPS 域名可省略端口，此时默认使用 443。传参时优先使用纯 URL；若 Agent 传入 Markdown 链接，显示地址与目标地址必须完全一致。

### UGLink host 失效处理

UGLink 查询优先使用 `UNC_ENV=prod|dev|test`，否则沿用 `~/.unc/release-source.json` 的安装环境；旧版 `release-env` 会按原环境名迁移并删除，默认生产。
测试环境请求 `https://api-test1.ugnas.com/api/p2p/v2/ta/nodeInfo/byAlias`；非法环境或损坏记录会报错。

`uglink_id` 是稳定标识，`host` / `server_url` 是根据当前中继节点解析出的访问地址。
UGLink 节点迁移后，旧 host 可能出现 DNS 失败、连接超时或无法访问；这不等于 token 失效。

当业务命令无法连接 NAS，且 `unc auth status --format json` 返回非空 `uglink_id` 时：

1. 运行 `unc auth refresh-host --format json`，用已保存的 UGLink ID 重新查询节点并更新 auth.json
2. 运行 `unc auth status --check --format json` 验证新地址与 token
3. 校验成功后重试原业务命令一次

```bash
unc auth status --format json
unc auth refresh-host --format json
unc auth status --check --format json
```

严格区分以下错误：

- DNS 失败、连接超时、旧域名不可达，且存在 `uglink_id` → 先 `auth refresh-host`
- HTTP 401、`invalid bearer token`、token 过期 → `auth login --force`，不要反复刷新 host
- `uglink_id` 为空 → 当前是 IP/非 ug.link 域名登录，`auth refresh-host` 不适用
- `source.server_url` 来自 flag 或 env → `--server-url` / `UNC_NAS_URL` 正在覆盖 auth.json；先移除覆盖，否则刷新结果不会生效

`auth refresh-host` 只更新 `host`、`port`、`server_url`，不会修改 token、用户信息或登录时间。

## 产品总览

> 以下业务命令均依赖 `~/.unc/auth.json` 缓存的 `server_url` 与 `token`，无需用户重复提供。


| 产品         | 用途                           | SocketID                            | 参考文件                                             |
| ---------- | ---------------------------- | ----------------------------------- | ------------------------------------------------ |
| `file`     | NAS 文件、标签与文件标签操作             | `ugreen.filemgr.internal.grpc`      | [file.md](./references/products/file.md)         |
| `docker`   | 容器、镜像、Compose 项目（10 查询 + 10 写） | `ugreen.dockerserv.internal.grpc`   | [docker.md](./references/products/docker.md)     |
| `download` | 建任务、查进度、暂停 / 继续 / 重试 / 移除   | `ugreen.downloadserv.internal.grpc` | [download.md](./references/products/download.md) |
| `storage`  | 磁盘、存储池、存储卷与 SMART（4 只读）    | `ugreen.storage.grpc`               | [storage.md](./references/products/storage.md)   |
| `app`      | 应用中心：查询、安装、更新、卸载、启停（4 只读 + 5 写） | `ugreen.app.grpc`                   | [app.md](./references/products/app.md)           |
| `search`   | 全局搜索：按文件名搜索、分页取结果、取消 / 删除任务 | `ugreen.search.grpc`                | [search.md](./references/products/search.md)     |
| `ctl`      | 控制面板：用户与群组、硬件与电源、UPS、系统版本（11 只读 + 2 写） | `ugreen.ctlserv.internal.grpc`      | [ctl.md](./references/products/ctl.md)           |
| `network`  | 网络常规配置与网卡连接（2 只读，控制面板转发） | `ugreen.ctlserv.internal.grpc`      | [network.md](./references/products/network.md)   |
| `taskmgr`  | 任务管理器：实时指标、服务与进程资源占用（9 只读） | `ugreen.taskmgr.internal.grpc`      | [taskmgr.md](./references/products/taskmgr.md)   |


各产品与 IDL 字段严格对应，请求路径都是 `/ugreen/opencli/v1/{socket_id}/{package.Service}/{Method}`。

**访问令牌按「权限节点」授权，每个节点声明若干个具体方法，网关逐个方法精确匹配。**
`unc file` 能用不代表 `unc docker` / `unc download` / `unc storage` / `unc app` / `unc search` / `unc ctl` / `unc network` / `unc taskmgr` 有权限——第一次报 `PermissionDenied`
时把错误里给出的方法名转达给用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌（令牌创建后权限不可修改），
不要换命令重试。若该错误的 `error_detail.recommended_action` 是 `install_component`，说明对应套件很可能没装，
没装的套件没有可授予的权限节点：先让用户在应用中心安装，再新建令牌。

调用失败时先读响应里的结构化字段，不要匹配错误文案：`error_detail` 是可直接执行的结论
（含 `recommended_action` 与 `requirements[]` 里的组件与版本），`compatibility_hint` 只是线索、
永远不含目标版本，`warnings[]` 是不改变结论的提示（最常见是令牌没有只读诊断权限）。
两者都没有、而错误说「未启用开放 CLI 通道」或「该方法在当前 NAS 上不可用」时，停止重试，
跑 `unc doctor` 拿到组件版本后再告知用户，不要凭空说升到哪个版本。

## unc doctor（体检）

```bash
unc doctor --format json          # 结构化报告
unc doctor --offline --format json # 不访问公网，只查 NAS
```

**什么时候跑：** 调用失败且响应里只有 `compatibility_hint`（线索，不含目标版本）时，
或用户问"我这台 NAS 支持哪些功能"时。**不要在每条命令前预跑**——业务命令自己会在失败时
给出诊断字段，预跑只是白花一次往返。

报告里 8 个检查项按 `cli / auth / nas / firmware / gateway / components / methods / warnings`
排列。转达给用户时看这三处：

- `overall_status`：`unhealthy` 表示连不上或没登录，`degraded` 表示有已知不可用的功能，
  `ok` 表示正常。**它和单项的 `status` 不是一回事**：有新版 CLI、读不到版本、缺诊断权限
  都只是单项 `warn` / `unknown`，不会让整体降级。
- `checks[].detail`（`methods` 项）：当前版本上确实不可用的方法。其中 `resolved_in` 为空
  表示**尚无已确认的修复版本**，这时只能说"该方法在当前版本不可用"，不能说"升到某版本就好"。
- `checks[].hint`（`firmware` / `warnings` 项）：缺少只读诊断权限时，这里列出需要授予的方法，
  转告用户新建访问令牌时授予包含它们的只读权限节点。若报错是「该方法在当前 NAS 上不可用」，
  说明这台 NAS 不开放该诊断方法，版本读不到是正常的，不要让用户去补授权。

**退出码不表示健康度。** 报告跑完就是 0；要让 `degraded` / `unhealthy` 变成非 0 得加 `--strict`。

## file 快速参考

`file` 走 protobuf 通道，文件操作子命令与 Linux 工具同名，并提供标签与文件标签能力：

`ls` `cat` `tee` `touch` `mkdir` `mkdir-share` `rm` `recover-recycle` `cp` `mv`
`find` `stat` `getfattr` `md5sum` `sha256sum` `ls-root` `du` `quota` `upload` `download` `tag`

**新建文件用 `touch`，改已有文件用 `tee`**：`unc file touch PATH --content "…"` 创建并写入；
`unc file tee` 只能写已存在的文件，目标不存在时报 `NotFound`。详见 [file.md](./references/products/file.md#file-tee)。

几条最容易用错的约定（报错里也会给出下一步命令，照着做即可）：

- **起点**：`unc file ls-root --root shared` 列出可访问的共享文件夹；`ls-root` 的 PATH 与 `--root` 必须给一个
- **跨目录改名分两步**：先 `mv SRC 目标目录 --yes`，再 `mv 目标目录/原名 新名 --yes`；`cp` 同理
- **恢复用回收站路径**：`rm` 输出的 `items[].data.receipt.final_path`（如 `/home/<user>/#recycle/<原名>`）原样传给 `recover-recycle`；回收站是扁平的，不保留原目录
- **标签命令先写 `TAG_ID`**：`tag file list TAG_ID` 按标签找文件；按路径查标签用 `tag file get PATH`
- **流式命令要等**：`ls -R` / `find` / `du` / `search title -R` 实测 3–50 秒。加 `--stream-timeout 120`，宿主工具的超时设得比它长；`--timeout` 对流式命令不生效

### 列出文件（ls）

```bash
# 省略 PATH 时列出当前用户个人文件夹 /home/<username>
unc file ls --format json

# 当前账户能访问的共享文件夹（不知道路径时从这里开始）
unc file ls-root --root shared --format json

# 列出指定路径
unc file ls /volume1/test --format json

# 递归：max_depth=0 表示不限深度，不是布尔开关
unc file ls /volume1/test -R --format json
# 普通 ls 固定发送 max_depth=1，使用 -R 时发送 0
# 磁盘占用深度仅使用分开的 -d N；不支持 -d2；省略时不限，显式 0 暂不支持
unc file du /volume1/test -d 2 --format json

# 大目录边收边输出，避免全量缓冲；递归要等，限定总时长
unc file ls /volume1/test -R --limit 0 --stream-timeout 120 --format raw
```



### 取值示例

```bash
# 单路径也要走 items[0]
unc file stat /volume1/test/a.txt --format json | jq -r '.items[0].data.stat.path'

# 流式命令用 entries
unc file ls /volume1/test --format json | jq -r '.items[0].entries[].name'

# int64 是字符串，比较前转数字
unc file ls /volume1/test --format json | jq '.items[0].entries[] | select((.size|tonumber) > 1000)'
```



### 标签与文件标签

```bash
unc file tag list --format json
unc file tag add 重要 --color '#FF4D4F' --format json
unc file tag get 1 2 --format json
unc file tag get 重要 已归档 --name --format json
unc file tag filter 1 --path /volume1/test -R --format json
unc file tag file get /volume1/test/a.txt --format json
unc file tag file add 1 /volume1/test/a.txt --format json
unc file tag file delete 1 /volume1/test/a.txt --yes --format json
```

`tag add` 的 `--color` 必填（`#RRGGBB`），用户没指定颜色时替他选一个，不能省略。
`tag filter` 与 `tag file list` 都按标签 ID 筛选文件，第一个参数是 `TAG_ID` 不是路径。用户 ID/用户名默认读取登录信息；
登录缓存缺少对应字段时，显式传 `--user-id` / `--user-name`。

### 上传、下载与目录配额

上传是一个 multipart POST、边读边发，没有大小限制也没有断点续传：失败后重跑同一命令从头传。
同名文件默认自动改名（看 `data.stat.path`），覆盖要 `--on-conflict replace --yes`；大文件加 `--verify` 让服务端核对 SHA-256，
并按带宽放宽 `--stream-timeout`（网关总超时 30 分钟）。

```bash
unc file upload ./report.pdf /volume1/docs/ --format json           # 上传到目录，沿用本地文件名
unc file upload ./big.iso /volume1/iso/big.iso --verify --stream-timeout 1800
unc file download /volume1/docs/report.pdf ./ --format json         # 下载到本机当前目录
unc file download /volume1/iso/big.iso ./big.iso --continue         # 断点续传
unc file quota get /volume1/share --format json                     # 单位 MB，"0" 表示未设置
unc file quota set /volume1/share --quota-mb 10240 --yes --format json
```

- `download` 本地文件已存在时会拒绝：覆盖用 `--force`，续传用 `--continue`；`-` 表示写到标准输出
- 中途失败的 `download` 会保留已写入的部分，错误信息给出字节数；按提示加 `--continue`，不要从头重下
- `unc file download`（NAS → 本机）和 `unc download create`（让 NAS 去下载 URL）是两回事

详细参数、扇出结构、枚举取值与错误处理见 [file.md](./references/products/file.md)。

## docker 快速参考

**10 个只读查询**，不需要 `--dry-run` / `--yes`：

`ps` `images` `search` `stats` `logs` `compose ls` `compose logs` `port-check` `dir-check` `gpu-check`

⚠️ `stats` 只统计应用中心的应用（参数取 `docker ps` 的 `application`），普通容器和拼错的名称都返回全 0、
不报错。**查容器 CPU / 内存一律用 `docker ps`。**

**9 个写操作**，必须先 `--dry-run` 预览、再加 `--yes`：

`start` `stop` `restart`（容器启停，同步） `rebuild`（重建容器应用） `compose up`（创建项目）
`compose start` `compose stop` `compose restart` `compose delete`

`pull`（拉取镜像）也是写操作，但只新增镜像，**不需要 `--yes`**；它是异步的，拉完用 `docker images` 确认。
镜像引用必须带标签，如 `nginx:latest`。

Compose 的四个生命周期命令**只需要 `project_name`**，而它就在 `compose ls` 的输出里；
`rebuild` 与 `compose up` 的入参则必须由用户提供（见下）。

```bash
unc docker ps --format json
unc docker ps --status running --format table
unc docker images --status unused --sort-by size --order desc --format json
unc docker logs <container_id> --format json          # 固定返回最近 200 条
unc docker compose logs blog --format json            # 项目聚合日志，整个项目总共最多 200 行
unc docker compose ls --update-available --format json
unc docker stop <container_id> --yes --format json    # 容器启停：ID 来自 docker ps，可给多个，输出 items[]
unc docker pull nginx:latest --format json            # 异步，拉完用 docker images 确认
unc docker port-check 8080 --format json              # 部署前预检
```

**枚举参数只接受小写短名**（`running` 而不是 `CONTAINER_STATUS_RUNNING`）；写错会当场
报错并列出合法取值。可重复的筛选参数支持逗号或多次传参。

**信封是** `data` **不是** `items[]`（一元调用、非扇出）：

```bash
unc docker ps --format json | jq -r '.data.result[].name'
unc docker ps --format json | jq '.data.result[] | select((.mem_used|tonumber) > 1e9)'
unc docker ps --format json | jq '.data.result[] | {name, port_mappings}'
```

`port_mappings` 只在容器运行时有值，`[]` 不代表没开端口。挂载卷、环境变量、重启策略、网络模式、健康检查
CLI 查不到，请用户去 NAS 的 Docker 界面看。

⚠️ `--status` 用的 `ContainerStatus`（`running`/`stopped`）与响应里 `status` 字段的
`ContainerDetailStatus`（`..._RUNNING`/`..._EXITED`/`..._RESTARTING`/`..._UPDATING`）
**不是同一套枚举**，不要把响应值回填到筛选参数。

### 写操作：参数只能来自用户

```bash
unc docker rebuild APP_ID --path /volume1/docker/app --param TZ=Asia/Shanghai --dry-run
unc docker rebuild APP_ID --path /volume1/docker/app --param TZ=Asia/Shanghai --yes

unc docker compose up --name blog --path /volume1/docker/blog --from-file ./compose.yml --dry-run
unc docker compose up --name blog --path /volume1/docker/blog --from-file ./compose.yml --run --yes
```

⚠️ `app_id`**、项目路径、各项** `--param` **在任何查询命令的输出里都找不到**——它们是应用中心
内部约定。**必须由用户提供或让用户从 NAS 的 Docker 界面抄给你，绝对不要自己编。**
用户只说「帮我重建 xxx」而没给参数时，正确做法是**问他要**，不是从 `docker ps` 里
挑个名字当 `app_id` 试。

`compose start/stop/restart/delete` 不受此限制，因为 `project_name` 查得到。

### Compose 生命周期：四个都是异步的

```bash
unc docker compose start blog --yes --format json     # 启动
unc docker compose stop blog --yes --format json      # 停止，保留容器与记录
unc docker compose restart blog --yes --format json   # 重启
unc docker compose delete blog --yes --format json    # 删除，不可逆
```

⚠️ 服务端只回执"请求已受理",**响应体是空对象 `{}`,成功不代表操作已完成**。
要确认结果就轮询 `compose ls` 看 `status`:`..._OPERATING` 表示还在处理,
别重复发同一个请求。

`delete` 额外注意:**应用中心管理的项目(带 `application_id`)删不掉,而且是静默的**
——服务端忽略请求但照样返回 `success: true`、退出码 0,与真删成功的响应完全一样
(真机实测)。**不要凭返回值报告"已删除"**,必须轮询 `compose ls` 确认项目真的消失了。

`--delete-images` 会连带删掉该项目使用、且未被其他项目引用的镜像(实测行为与文档一致),
默认不删。

详见 [docker.md](./references/products/docker.md)。

## download 快速参考

```bash
unc download create https://example.com/ubuntu.iso --format json
# → {"data": {"task_id": "10086", "task_status": "TASK_STATUS_NOT_STARTED"}}

unc download ls --format table                # 全部任务（含已完成）及进度
unc download status 10086 --format json       # 指定任务，结果在 data.tasks[]（数组），单个取 .data.tasks[0]

unc download pause 10086 --format json      # ZIP 任务不能暂停，会列在 skipped_task_ids，不算失败；已完成/失败的任务会让整条命令失败
unc download resume 10086 --format json     # 只表示重新排队
unc download retry 10086 --format json      # 只处理 FAILED 的任务
unc download rm 10086 --yes --format json   # 移除任务，已下载的文件保留
```

**五条硬约束**：

1. **记下** `task_id`；丢了用 `download ls` 找回
2. `pause` / `resume` / `retry` / `rm` 在协议里把空列表当作**全部任务**：CLI 要求给 TASK_ID 或显式 `--all`。
   **只有用户明确说"全部"时才用 `--all`**
3. `saved_path` / `file_name` **只在** `TASK_STATUS_COMPLETED` **时才保证有值**，
  之前读到空串是正常的，不要据此判定失败
4. `resume` / `retry` 成功只表示任务重新排队（对已完成的任务也回成功但不起作用），要继续 `download status` 确认在下载
5. `pause` 只能暂停下载中、排队中的任务：点名了已完成或已失败的任务时整条命令 `FailedPrecondition`（HTTP 400），
   **但同批其他任务已被暂停**——先 `download status` 核对，不要原样重试

轮询到 `TASK_STATUS_COMPLETED` 或 `TASK_STATUS_FAILED` 为止。看到 `TASK_STATUS_PAUSED`
要停止轮询并告知用户，用户要继续时用 `download resume`。**不要每秒查一次**，token 有每分钟请求额度。

磁力链等带 `?` `&` 的 URL 必须用单引号包起来。

详见 [download.md](./references/products/download.md)。

## storage 快速参考

**全部是只读查询**，每条命令一次返回全部结果，没有分页。不能创建、扩容、删除存储池或卷。

```bash
unc storage disk ls --format json      # 内置磁盘：型号、容量、健康状态、温度
unc storage pool ls --format json      # 存储池：RAID 级别、状态、描述、组成磁盘、池下的卷
unc storage volume ls --format json    # 存储卷：容量、文件系统、挂载点、警告、描述
unc storage disk smart --yes --format json    # 原始 SMART，敏感，需用户同意
```

**四条硬约束**：

1. **容量是字符串**（`"size": "4000787030016"`，字节）；`total` 为 `"0"` 表示未挂载，
  不要据此算使用率
2. `temperature` 为 `0` 表示**读不到**，不是 0 摄氏度；磁盘 `status` 为 `UNSUPPORTED`
  表示无法判断，不要说成「正常」
3. **缺盘、单盘故障不会让命令失败**：`success` 为 `true` 时仍要逐项看 `pool ls` 的
  `status`、`disks[].status` 与 `disk ls` 的 `status`；池 `status` 为 `POOL_STATUS_GOOD`
  也要再看 `disks[].status`
4. **序列号默认遮蔽为** `***`，用户明确要序列号时才加 `--show-serial`；
  `disk smart` 只在用户明确要 SMART 原始数据时使用，先说明内容敏感并取得同意

详见 [storage.md](./references/products/storage.md)。

## app 快速参考

```bash
unc app ls --installed --format table             # 已安装的应用
unc app ls --update-available --format json       # 有可用更新的应用
unc app search jellyfin --format json             # 按关键词找应用 ID（最多 20 个字符）
unc app get com.ugreen.photos --format json       # 单个应用详情，含 install_parameters
unc app status com.ugreen.photos --format json    # 安装 / 运行 / 自启状态

unc app install com.example.app --path /volume1 --dry-run
unc app install com.example.app --path /volume1 --yes --format json
unc app update com.ugreen.photos --yes --format json
unc app uninstall com.example.app --yes --format json
unc app start com.ugreen.photos --yes --format json
unc app stop com.ugreen.photos --yes --format json
```

**四条硬约束**：

1. 写操作都需要**管理员** token（否则 `Code(1008)`），都要先 `--dry-run`、用户同意后加 `--yes`
2. `install` / `update` / `uninstall` **等到每个应用的终态才返回**（服务端结果流），输出每个应用一项的
   `items[]`，逐项看 `success`；失败项的 `error` 带服务端原因。安装要给 `--path`（安装卷）
3. **超时或断线后不要重复提交**（断开不取消已开始的操作，协议也没有幂等键）：先 `unc app status <APP_ID>`
   看 `is_installed`。`run_state` 为空是正常的——工作流结束后服务端会清除它
4. `search` 搜不到端口应用与门户应用（开放 CLI 不带客户端版本），找不到时改用 `unc app ls` 再筛

`start` / `stop` 是同步的，返回即完成。

详见 [app.md](./references/products/app.md)。

## search 快速参考

```bash
unc search title report --path /volume1/docs -R --format json              # 按文件名找，返回排序后的第一页
unc search title --path /home/alice -R --class video --min-size 1G --sort-by size --order desc --format table
unc search title 合同 --path /volume1 -R --suffix pdf --limit 20 --format json
unc search results <task_id> --offset 100 --format json                     # 有 next_offset 时继续取
unc search rm <task_id> --format json                                       # 用完释放
```

**三条硬约束**：

1. 条目路径：`search title` 在 `data.results.ordered_items[]`，`search results` 在 `data.ordered_items[]`（没有 `results` 层）。
   翻页跟着 `data.next_offset` 走、每页同样的 `--sort-by`，**没有这个键才是取完**（别用 `total_count` 判断）；
   `data.task_removed` 不是 `true` 时用完 `search rm`；是 `true` 时任务已删，再 `cancel` / `results` / `rm` 都回
   `NotFound`（`任务不存在`），属正常，不需要取消
2. `--path` 尽量给出范围，并按需加 `-R`（默认**不**搜子文件夹）。只给关键字、不限范围时结果可能很多，先加 `--limit`
3. 文件名关键字不区分大小写；按内容搜索文档不是这个命令。`file find` 是另一套按路径遍历的搜索，
   范围小、要按深度控制时用它，大范围按名字找优先用 `search title`

详见 [search.md](./references/products/search.md)。

## ctl 快速参考

```bash
unc ctl user ls --format json                         # 用户：uid、用户名、角色、群组、是否过期
unc ctl group ls --format table                       # 自建群组与成员（不含内置 admin / users / ughomeusers；成员列就是 UID:用户名）
unc ctl hardware fan --format json                    # 另有 beep / cpu / led / zram / power / ups
unc ctl os identity --format json                     # 型号与系统版本（旧版控制面板上不可用，改用 unc doctor）
unc ctl os update-status --format json                # 有没有系统更新（只读，不触发更新）
printf '%s' "$PW" | unc ctl user create bob --password-stdin --dry-run    # 写操作：先预览
unc ctl user ls --name bob --format json                                   # add-member 前：确认用户存在，取 uid
unc ctl group ls --format json                                             # add-member 前：确认群组在自建列表里、用户还不在组内
unc ctl group add-member 1000 1001:bob --dry-run                           # 写操作：两边核对通过后再预览
```

1. 两个写操作先 `--dry-run` 给用户看，同意后才加 `--yes`；`--role admin` 必须是用户明确要求的
2. 密码只能 `--password-stdin` 传入，不要写进命令行、不要复述；输出里的密码与 UPS 凭据恒为 `***`
3. uid、gid、用户名都从 `user ls` / `group ls` 取；成员写成 `UID:用户名`，两半都要。
   `group add-member` 前**必须先查**：群组在 `group ls`（只列自建群组）里、用户存在且还不在组内；
   有一项不满足就停下告诉用户，查询被拒时也不能跳过核对直接执行。内置的 admin / users / ughomeusers 不能添加成员，
   没有合适的群组时请用户到「控制面板 → 用户管理 → 用户组」新建
4. `user ls` 不加分页参数时返回全部用户；没有按状态筛选（设备忽略），找过期账号看 `user_base.is_expired`
5. `hardware zram`、`os identity`、`os update-status` 在旧版控制面板（1.19.0.0163）上不可用，1.20 起可用；报不可用时不要重试
6. 改用户、删用户、改硬件设置、装系统更新都做不到，请用户去「控制面板」

详见 [ctl.md](./references/products/ctl.md)。

## network 快速参考

```bash
unc network iface ls --format json      # 各网卡：链路、速率、MAC、IPv4 / IPv6
unc network iface ls eth0 --format json
unc network general --format json       # 默认网关、DNS、代理
```

1. **只读**，改网络配置做不到（改错会失联），请用户去「控制面板 → 网络」
2. `connection` 为 `CONNECT_STATUS_DISCONNECTED` 是链路断（网线没插）；**有没有地址看 `ipv4.ip_addr`，不要看 `ipv4.status`**
   （已连通、有地址的网卡 `status` 也是 `IP_STATUS_ENABLED`）
3. 指定的网卡名不存在时不报错，`ifaces` 为空；代理密码恒为 `***`

详见 [network.md](./references/products/network.md)。

## taskmgr 快速参考

```bash
unc taskmgr overview --format json                       # 一条看全：CPU、GPU、内存、风扇、网口、硬盘、存储空间
unc taskmgr process ls --sort cpu --top 10 --format json # 最占 CPU 的进程（--sort mem 看内存）
unc taskmgr service ls --sort mem --top 10 --format json # 最占内存的服务
unc taskmgr net --format json                            # 也有 cpu / gpu / mem / disk / volume
```

1. **旧版任务管理器（1.18.0.0033）上 9 个方法都不可用**（1.20 起可用）：报「不可用」时停止重试，告诉用户当前版本不支持
2. **瞬时值**：一次采样不代表趋势，要判断「一直很高」就隔几秒再调一次
3. **单位不统一**：网络与进程 / 服务的读写是 字节/秒，硬盘与存储空间是 **千字节/秒**；内存、容量是字节；数值大多是字符串
4. 温度为 0 是读不到；`net` / `disk` / `volume` 里 `name` 为 `overview` 的是合计
5. 不能结束进程或停止服务，请用户去「任务管理器」

详见 [taskmgr.md](./references/products/taskmgr.md)。


### 本地操作预览

`auth logout/reset/import/workbuddy`、`plugin install/uninstall workbuddy` 与 `skill setup` 支持 `--dry-run`。
认证清理预览不删除文件或停止登录服务；导入预览校验认证包和覆盖条件，不保存凭据或显示 token。
WorkBuddy 登录预览不启动进程、不监听端口、不返回可用登录 URL。
Skill 预览校验源目标路径并展示替换计划，不写文件；插件预览不执行脚本。
这些预览不保证实际写入、脚本执行或远端认证成功。
