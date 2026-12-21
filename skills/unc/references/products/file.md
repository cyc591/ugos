# file 产品参考（protobuf 通道）

NAS 文件操作命令组，走 **protobuf 开放 CLI 通道**（`POST /ugreen/opencli/v1/ugreen.filemgr.internal.grpc/{service}/{method}`），
请求与响应都是 pb 编码；文件操作对应 `ugidl.filesystem.Filesystem`，Tag、目录配额与文件上传/下载对应
`filemgr.Filemgr`。

`unc file` 使用 `~/.unc/auth.json` 中的登录态。

## 命令索引

| 命令 | Linux 对应 | pb_method | 说明 |
|------|------------|-----------|------|
| [`file ls`](#file-ls) | `ls` | `Readdir` | 列出目录（流式） |
| [`file cat`](#file-cat) | `cat` | `ReadFile` | 读文件（分块循环） |
| [`file tee`](#file-tee) | `tee` | `WriteFile` | 写入**已存在**的文件（覆盖 / 追加 / 局部修改） |
| [`file touch`](#file-touch) | `touch` / `touch -t` | `CreateFile` / `Chtimes` | 创建文件；`-t` 改时间 |
| `file mkdir` | `mkdir` | `CreateDir` | 创建目录 |
| [`file mkdir-share`](#file-mkdir-share) | — | `CreateShareFolder` | 共享文件夹 |
| [`file rm`](#回收站rm-与-recover-recycle) | `rm` | `DelPath` | 删除（默认进回收站） |
| [`file recover-recycle`](#回收站rm-与-recover-recycle) | — | `RecoverFromRecycle` | 回收站恢复，传**回收站内路径** |
| [`file cp`](#file-mv-目标参数规则) | `cp` | `CpMovePath` | 复制（`type=false`），`DST` 规则同 `mv` |
| [`file mv`](#file-mv-目标参数规则) | `mv` | `CpMovePath` / `Rename` | 移动/重命名 |
| [`file find`](#file-find) | `find` | `Find` | 搜索（流式） |
| `file stat` | `stat` | `Stat` | 元数据 |
| `file getfattr` | `getfattr` | `Getfattr` | 扩展属性 |
| `file md5sum` | `md5sum` | `Md5sum` | MD5 |
| `file sha256sum` | `sha256sum` | `Sha256sum` | SHA-256 |
| [`file ls-root`](#路径从共享文件夹开始) | — | `CategoryOrFileDirList` | 根上下文列目录；PATH 与 `--root` 必须给一个，`--root shared` 列出共享文件夹 |
| [`file du`](#file-du) | `du` | `Du` | 磁盘占用（流式） |
| [`file quota get/set`](#file-quota) | — | `GetQuota` / `SetQuota` | 目录配额（单位 MB） |
| [`file upload`](#file-upload) | `scp` 上传 | `UploadFile` | 本机文件 → NAS（multipart 流式，单个 POST） |
| [`file download`](#file-download) | `scp` 下载 | `DownloadFile` | NAS 文件 → 本机（服务端流式） |
| [`file tag`](#file-tag) | — | `filemgr.Filemgr` Tag RPC | 标签与文件标签 |

每个命令的完整参数以 `unc file <命令> --help` 为准。

## file du

```bash
unc file du /volume1/photo -d 2 --format json
```

仅使用分开的 `-d N` 指定最大递归深度，不支持 `-d2`、`-d=2` 或组合短参数；省略时不限。N 必须为正整数且不超过 2147483647，显式 `-d 0` 暂不支持。
普通 `file ls` 固定向后端传 `max_depth=1`；使用 `-R` 请求递归时传 0。

## Agent 规范

1. 始终加 `--format json`（`cat` 取原始内容用 `--format raw`）
2. **路径从共享文件夹开始**：不知道路径时先 `unc file ls`（个人文件夹）或 `unc file ls-root --root shared`（共享文件夹列表），
   再用返回的路径；`/volume1` 这类卷根不可访问（见[路径从共享文件夹开始](#路径从共享文件夹开始)）
3. `mkdir-share` / `rm` / `mv` / `tee` / `quota set` / `upload --on-conflict replace` / `tag delete` / `tag file delete`
   先 `--dry-run`，确认后加 `--yes`
4. **`--mode` 按子命令区分**：`touch` 创建文件和 `mkdir` 创建目录时是数字八进制权限，`644`、`0644`、`0o644` 等价；含 `8/9` 或符号权限会被拒绝。`tee --mode` 是 `write`（默认，覆盖）、`append`、`patch` 写入模式枚举，不接受权限值
5. **声明 `PATH...` 的命令输出恒为 `items[]`**，即使只传一个路径
6. 普通 `ls` 的后端深度固定为 1；使用 `-R` 请求递归（后端深度为 0，不限）
7. `find` 的 `--min-size` / `--max-size` 写带单位的值（`10K`、`4M`）
8. `cp` / `mv` 的 `DST` 是已存在的目录或（仅 `mv`）纯文件名（见[目标参数规则](#file-mv-目标参数规则)）
9. `--dry-run` 优先请求服务端预演，需要登录与联网；不支持预演的请求使用本地计划。
10. 标签命令的位置参数先写 `TAG_ID`（`tag file list` / `tag filter` / `tag file add|delete`）；按路径查标签用 `tag file get PATH`
11. 递归与流式命令加 `--stream-timeout`（见[超时](#超时)）

### --yes 门禁

普通文件查询无需加 `--yes`。真实执行时，`mkdir-share`、`tee`、`mv`、`rm`、`quota set`、
`upload --on-conflict replace`、`tag delete`、`tag file delete` 强制要求该参数（全部命令见
[SKILL.md 重要操作](../../SKILL.md#重要操作)）；`--dry-run` 无需确认。
`cp`（包括 `--on-conflict replace`）、`touch`、`mkdir`、`recover-recycle`、
`tag add`、`tag file add` 会修改数据，但当前 CLI 没有强制 `--yes` 门禁，仍需按用户授权范围执行。
`--yes` 不授予文件权限，也不能代替覆盖、删除等操作的影响检查。

## 固件差异

**先照常调用，遇到特定错误再降级——不要预设某个命令不可用。**
下面是**可能**出现的固件差异，取决于设备版本，不是当前普遍状态。

| 症状 | 含义 | 处理 |
|------|------|------|
| `Unimplemented`「该方法在当前 NAS 上不可用」 | 该套件版本没实现这个方法 | 停止重试；先读响应里的 `error_detail` / `compatibility_hint`，没有再跑 `unc doctor`，不要凭空说"升级到某版本" |
| `grpc: client streaming protocol violation` | 旧固件不支持 WebSocket 透传，影响 `ls` / `find` / `du` | 停止重试，列目录改用 `unc file ls-root`（一元调用，不走流式） |
| `error_detail.subtype` 为 `compat_secure_transport_required` | 访问地址（UGLink 中继或反向代理）把流式连接降成了明文，`ls` / `find` / `du` / `tag filter` 等流式命令不可用，一元命令正常 | 停止重试；经 UGLink 中继时是旧版 NAS 系统的网关所致，建议用户升级 NAS 系统，或改用设备局域网地址 `https://<NAS-IP>:9443` 登录；只需列目录时可暂用 `unc file ls-root` |
| `compatibility_hint.signal` 为 `grpc_unavailable` | 套件服务暂不可用，多半是在应用中心被停用或正在重启 | 转告用户去应用中心确认该套件在运行，稍后再试；可跑 `unc doctor` 看 `components` 里的 `service` |

**判断依据优先看结构化字段，不要匹配文案。** 兼容性失败时响应里会多出两个字段，
两者互斥：

- `error_detail`：可直接执行的结论。`recommended_action` 说明动作，
  `requirements[]` 给出组件、当前版本与需要的版本。`evidence` 为
  `confirmed`（网关明说）或 `inferred`（内置矩阵 + 实测版本推得）。
- `compatibility_hint`：只是线索，`evidence` 恒为 `suspected`，**永远不含目标版本**。
  可以把 `current_version` 与 `known_issue` 转达给用户，但不要据此编造升级目标。

另有 `warnings[]`：不改变结论的提示，最常见的是令牌没有只读诊断权限，
导致组件版本读不到——把里面列出的方法转告用户，新建令牌时授予包含它们的只读权限节点即可。

`error_detail.subtype` 为 `compat_method_not_provided` 表示这台 NAS 没有向开放 CLI 开放该方法
（固件 1.20 的文件管理 1.21.0.0029 上，ls、stat、cat、mkdir、rm、cp、mv、find、du、标签等都是这种情况，
只有目录配额与下载可用）：重试、重新登录、换令牌都没用，直接告诉用户这项操作在这台 NAS 上用不了。

流式透传（`ls` / `find` / `du`）在 2026-08-26 已修复。

**`du` 在 filemgr 1.17.20.0033 上返回 `Unimplemented`**（服务端桩，
2026-09-08 实测）。2026-09-10 在 filemgr **1.17.20.0045** 上复测已恢复。
方法可用性不随版本单调递增（`du` 在 2026-08-27 也曾可用），
**不要用历史记录推断当前设备的能力**——跑 `unc doctor` 看 `methods` 一项，
或直接读失败响应里的 `error_detail` / `compatibility_hint`。

**一元调用报「路径不存在」但路径确实存在时，可能是套件服务停了。** 套件停掉后网关对一元
调用返回的响应与业务 NotFound 逐字节相同（404 + protobuf 空体），客户端无法区分。
用同一套件的流式方法复核一次（如 `unc file du <目录>`），若响应里出现 `signal` 为 `grpc_unavailable` 的
`compatibility_hint`，即可确认是服务未运行，应提示用户去应用中心检查该套件。
`unc doctor` 会直接探测套件 socket：`components` 检查里该套件显示 `service: stopped`、
`issue: service_stopped`，即可确认是服务没在跑，而不是文件不存在。

**经 UGLink 中继地址（`https://<id>.ug.link`）访问时，流式命令能否使用取决于 NAS 系统的网关版本。** 旧版网关
（如 UGOS 1.19.1.0081）把经中继转来的流式连接当成明文拒绝，`ls` / `find` / `du` / `tag filter` 等返回
`compat_secure_transport_required`；网关修复后，UGOS 1.20.0.0115 上经中继的全部流式命令（含 `download`、`search title`，
以及 UGOS 1.20.0.0117 上 `app install` / `update` / `uninstall` 的结果流）都可用。不要预先假设中继不支持流式：照常调用，只有响应里真的出现 `compat_secure_transport_required` 时，
才建议用户升级 NAS 系统，或改用设备的局域网地址加端口 9443。
若地址返回的是网页或裸 404，CLI 会提示「未路由开放 CLI 通道」，同样应改用局域网地址。

**`mode` 字段不可靠**：API 新建的路径 mode 与磁盘一致，但部分既有路径返回 0
（`--format table` 里显示为 `d---------`）。**不要用它判断权限**；当前 CLI 暂无可靠的权限掩码查询命令。

服务端会返回标准 gRPC 码之外的自定义码（如 1301 `Access not allowed`），
CLI 渲染为 `Code(N)` 并保留原始文案；常见的几个（1301、1352、1365、`root_path is invalid`）后面会附上真正的原因与下一步命令，照着做即可。

## 输出结构

### 扇出：`items[]` 恒定存在

Filesystem 服务 CLI 接入 18 个方法（对应 17 个子命令），其中多数 pb `path` 是**单值 string**，而 CLI 允许传多个路径，
所以 CLI 会逐个发请求再聚合。凡是 `PATH...` 命令，输出结构不随参数个数变化：

```jsonc
{
  "success": true,
  "action": "/ugidl.filesystem.Filesystem/Stat",
  "items": [
    { "path": "/volume1/test/a.txt", "success": true,  "data": { "stat": { ... } } },
    { "success": false, "error": "NotFound ... (路径不存在: /volume1/test/b.txt)" }
  ]
}
```

固定用 `.items[N]` 取值，**不要**写只在单路径下成立的 `.data`：

```bash
unc file stat /volume1/test/a.txt --format json | jq -r '.items[0].data.stat.size'
```

流式命令（`ls` / `find` / `du` / `tag filter` / `tag file list`）的每项用
`entries` 而不是 `data`：

```bash
unc file ls /volume1/photo --format json | jq -r '.items[0].entries[].name'
```

**部分失败不会中断**：其余路径照常执行，失败项只输出 `success: false` 与
`error`，目标路径保留在错误文本中，整体退出码非 0。

### 三个编码陷阱

1. **int64 / uint64 是 JSON 字符串**，int32 是数字。同一对象里会同时出现
   `"size": "1024"` 和 `"permission_mask": 7`。
   写 `.size > 100` 会类型报错，需要 `(.size | tonumber) > 100`。
2. **bytes 字段恒为 Base64**（`cat` 的 `data`、`getfattr` 的 `value`）。
   要精确字节请用 `--format raw`。
3. 字段名是 proto 原名，因此 `ls-root` 里是 `share_folder_id` 而不是 Web API 的 `id`。

## 路径从共享文件夹开始

访问权限按**共享文件夹**授予。`/volume1`、`/volume2` 这类存储卷根目录本身不是共享文件夹，任何账户都不能直接访问——
这是权限模型，不是故障：

| 命令 | 对卷根的结果 |
|------|--------------|
| `file ls /volume1` | `Code(1301) Access not allowed` |
| `file stat /volume1` | `PermissionDenied (HTTP 403)` |
| `file find /volume1 …` | `root_path is invalid`（看起来像参数错，实际是没有权限） |
| `file quota get /volume1` | `Code(1301)` |

正确的起点：

```bash
unc file ls --format json                          # 当前用户个人文件夹 /home/<username>
unc file ls-root --root shared --format json       # 当前账户能访问的全部共享文件夹
unc file ls /volume1/photo --format json           # 再进具体的共享文件夹
```

要在整个卷里 `find`，把 `ls-root --root shared` 返回的共享路径作为多个 `ROOT_PATH` 一次传入。
`find` 对不存在与无权访问的路径都只报 `root_path is invalid`；路径确实存在时先 `unc file stat <路径>` 确认能否访问。

## file ls

省略 `PATH` 时，默认列出当前登录用户的个人文件夹 `/home/<username>`；登录信息缺少
用户名时会明确报错。

普通 `ls` 固定发送 `max_depth=1`；`-R` 请求递归时发送 0（不限深度）：

| 参数 | max_depth | 含义 |
|------|-----------|------|
| 无递归参数 | 1 | 仅直接子项（默认） |
| `-R` | 0 | 递归到底 |

```bash
unc file ls --format json                              # 当前用户个人文件夹
unc file ls /volume1/test --format json
unc file ls /volume1/test -R --limit 0 --format raw    # 大目录：边收边输出
unc file ls /volume1/a /volume1/b --format json        # 多路径 → items[]
```

`--limit 0` 表示不限条数。大目录务必配 `--format raw`，否则 JSON 包体需要全量缓冲。

参数以当前命令帮助为准，完整说明见仓库 `docs/file-commands.md`。

## file cat

`ReadFile` 是一元方法，CLI 按 `offset` 反复请求直到 `eof`。

```bash
unc file cat /volume1/demo/a.txt --format raw                    # 精确字节
unc file cat /volume1/demo/a.txt --offset 100 --length 50 --format raw
unc file cat /volume1/demo/a.txt --format json                   # data 为 Base64
```

`--chunk-size` 控制单次请求字节数（默认 1 MiB）。

## file touch

不带时间参数时创建文件，带 `-t` / `--timestamp` / `--atime` / `--mtime` 时改时间戳：

```bash
unc file touch /volume1/demo/new.txt --format json
unc file touch /volume1/demo/a.txt --content "hello" --mode 0644 --format json
unc file touch --timestamp 1781779200 /volume1/demo/a.txt /volume1/demo/b.txt --format json
```

**`touch --mode` 设置创建权限，使用数字八进制**：`644` / `0644` / `0o644` 等价；`420` 表示 `0420`，含 `8/9` 或符号权限报错。
`-t` 接收 Linux 日历时间 `[[CC]YY]MMDDhhmm[.ss]`，使用 CLI 本地时区；Unix 秒数使用 `--timestamp`。

二进制内容用 `--content` 加 `--base64`；本机已有的文件（尤其是大文件）直接用 [`file upload`](#file-upload) 传到 NAS，不要先 `touch` 再 `tee`。

内容只取 `--content`，`touch` 不读标准输入（不给就是空文件）；要从管道写入用 `file tee`。
`--exclusive` 撞到已存在的文件时报「目标已存在」，这时不要加 `--on-conflict`——`touch` 没有这个参数。

## file tee

**只能写已经存在的文件**，目标不存在时报 `NotFound`（路径不存在）。新建文件用 `file touch --content`。

```bash
unc file tee /volume1/demo/a.txt --content "hello" --format json                    # 覆盖（默认）
unc file tee /volume1/demo/a.txt --content "more" -a --format json
unc file tee /volume1/demo/a.bin --from-file ./local.bin --format json               # 本地文件或二进制
```

追加用 `-a/--append`；扩展 `--mode` 为 `write`（默认）、`append` 或 `patch`（配合 `--offset`）。
`--append` 与 `--mode` 不能同用，`--offset` 只能用于 `patch`。覆盖会丢掉原内容，属于重要操作。

## file mv 目标参数规则

`cp` 与 `mv` 相同，`DST` 不是通用的完整目标路径：

| 操作目的 | `DST` 格式 | 走的方法 |
|----------|------------|----------|
| 跨目录移动，保留原名 | 已存在的目标目录绝对路径 | `CpMovePath` |
| 同目录重命名 | 不含 `/` 的纯文件名 | `Rename` |

```bash
# 正确：跨目录移动，DST 是目录
unc file mv /volume1/demo/a.txt /volume1/archive --yes --format json

# 正确：同目录重命名，DST 是纯文件名
unc file mv /volume1/demo/old.txt new.txt --yes --format json

# 错误：DST 含目标文件名
unc file mv /volume1/demo/a.txt /volume1/archive/a.txt --yes --format json
```

跨目录移动并改名必须拆成两步：

```bash
# 想要 /volume1/archive/b.txt
unc file mv /volume1/demo/a.txt /volume1/archive --yes --format json    # 1. 以原名放进目录
unc file mv /volume1/archive/a.txt b.txt --yes --format json            # 2. 同目录改名
```

`cp` 没有 Rename 分支，纯文件名会被 CLI 直接拒绝；复制并改名同样拆两步（`cp` 到目录，再 `mv` 纯文件名）。
DST 写成"目录/新文件名"时服务端返回 `1352 Target location does not exist` 或 NotFound（文案可能点名的是 SRC）——
CLI 会在错误里按你给的 SRC / DST 写出上面这两条命令，照着执行即可，不要去怀疑 SRC。
冲突处理用 `--on-conflict skip|replace|rename`。

## file find

`root_path` 是唯一天然支持多路径的字段，因此 `find` 只发一次请求。

```bash
unc file find /volume1/photo /volume2/photo --name '*.jpg' --category image --format json
unc file find /volume1/docs --min-size 10K --max-size 4M --format json
unc file find /volume1/docs --time mtime --since 1774316600 --stream-timeout 120 --format json
```

`-type/--type` 取值：`d`（目录）`f`（文件）。媒体分类改用 `--category image|video|audio|archive|doc|font|app`，不能与类型同用。
`--time` 取值：`birth` `mtime` `atime` `dtime`；`--since/--until` 使用 Unix 秒数且必须指定 `--time`。
支持原生写法 `-name`、`-type`、`-maxdepth`；`-maxdepth` 只能为正整数，省略时不限。

**尺寸单位**：`--min-size` / `--max-size` 接受 `1500`（字节）、`10K`、`4M`、`2G`。
服务端字段单位是 KB，CLI 会保守取整（min 向上、max 向下）并在 stderr 提示。

`task_id` 在 envelope 顶层出现一次，不会重复在每条结果里。

`ROOT_PATH` 用共享文件夹或其下的目录，卷根 `/volume1` 不行（见[路径从共享文件夹开始](#路径从共享文件夹开始)）。

## file mkdir-share

`PATH` 会被拆成 `volume` + `name`，共享文件夹只能位于卷下一级：

```bash
unc file mkdir-share /volume1/team --dry-run --format json
unc file mkdir-share /volume1/team --yes --format json    # volume=volume1, name=team
unc file mkdir-share /volume1 --name team --yes --format json
```

`/volume1/a/b` 会报错。以下 4 个开关是**三态**的：不传表示沿用 NAS 默认，
显式传 `--flag=false` 与不传**不等价**：

`--network-places-hide` `--no-permission-hide` `--enable-recycle` `--allow-only-admin-recycle`

真实创建需要 `--yes`；`--dry-run` 请求服务端预演，无需确认但需要登录和联网。
`--name` 必须是单层目录名，不能为 `.`、`..` 或包含 `/`，错误结果中的路径按实际卷名与共享名组装。
CLI 当前没有共享删除/注销接口；共享创建前须明确说明，后续清理通过 NAS 共享文件夹管理界面完成。
不得调用普通 `file rm` 或 `file rm --permanent` 作为创建共享的撤销步骤。

## file rm 的共享保护与结果验证

真实执行及远端试运行前，CLI 分页查询当前用户可见的共享注册列表，拒绝共享根目录及其祖先。
普通文件和共享目录内部的文件仍按原多路径规则处理；共享查询失败、分页不完整或条目缺少注册信息时，不发送删除请求。
因此 `rm` 除 `DelPath` 授权外，还依赖 `CategoryOrFileDirList` 的读取权限。

真实删除只有在完成回执之后，且通过 `Stat` 收到服务端路径不存在的响应时才返回 `success: true`。
回执缺失/失败、路径仍存在或无法核实时返回 `success: false` 与非零退出码，不保留成功业务数据。
删除已经发送后才发生的核实失败不代表没有副作用，先核对当前状态，不要自动重试。
HTTP 路由的裸 404 不算路径不存在；验证还需要 `Stat` 授权。

`rm --dry-run` 保留共享注册保护检查，发送服务端预演；不做删除后的存在性检查，不代表真实删除成功。
共享预检是当前用户可见列表的客户端护栏，不能解决其他用户不可见注册项、服务端路径别名或并发注册的全部情况。
服务端仍需保护共享根目录并提供专用注销能力，不能把 `DelPath` 的成功当作共享注销证明。

## 回收站：rm 与 recover-recycle

`rm` 默认把路径移入回收站。**回收站是扁平的**：删除的文件以原名直接放在 `#recycle` 下，不保留原目录层级，
例如 `/home/alice/docs/a.txt` 删除后在 `/home/alice/#recycle/a.txt`。

`recover-recycle` 要传**回收站里的路径**。传回收站外的路径（如删除前的原路径）服务端什么也不做，
CLI 会报「不在回收站内，未恢复」并以非零退出；`--dry-run` 判断不了路径是否在回收站内：

```bash
unc file rm /home/alice/docs/a.txt --yes --format json \
  | jq -r '.items[0].data.receipt.final_path'                      # → /home/alice/#recycle/a.txt
unc file recover-recycle /home/alice/#recycle/a.txt --format json  # 恢复到原位置
```

- 删除后**记下 `data.receipt.final_path`**，恢复时原样传给 `recover-recycle`
- 没记下时 `unc file ls <回收站目录>`（如 `/home/<用户>/#recycle`）按原名找
- 同一路径恢复过后再恢复同样报 1365：先 `unc file stat` 原路径，看它是否已经回来
- `rm --permanent` 不经过回收站，不能恢复
- 普通删除或远端试运行返回回收站未开启且无删除回执时，CLI 提示原因并返回失败，不自动重试。
  先核对目标当前状态，并向用户说明永久删除无法通过回收站恢复；取得明确授权后，
  仅对用户确认的路径重新执行 `unc file rm PATH --permanent --yes`，不得沿用原批次重新删除其他路径。

## 修改 ACL（不提供）

`setfacl`（`ModifyPathAcl`）直接改写路径 ACL，风险过高，已从 CLI 移除。用户要求改权限时，
告诉用户请在 NAS 文件管理界面设置，不要尝试调用 `setfacl` 子命令（已不存在，会报 `unknown command`）。

## file quota

```bash
unc file quota get /volume1/share /volume1/team --format json   # items[]，每项 data.quota
unc file quota set /volume1/share --quota-mb 10240 --dry-run
unc file quota set /volume1/share --quota-mb 10240 --yes --format json
```

- `quota` 单位是 **MB**，是字符串（`"10240"`）；**`"0"` 表示未设置配额**，不是配额为零
- 配额作用于个人 / 共享文件夹这一级（如 `/home/<user>`）：对其下子目录设置会返回 `Code(1005)`，
  对 `/volume1` 这类卷根查询会返回 `Code(1301) Access not allowed`
- `quota set` 必须显式写 `--quota-mb`；配额立即生效，超出配额的写入会失败，先确认目录已用量，
  再向用户确认数值
- `--quota-mb 0` 取消配额、恢复为不限（真机验证过）；用户要「取消配额」时用它
- `--dry-run` 的响应与真实设置完全相同（都是 `{}`），只能靠信封里的 `"dry_run": true` 区分；
  向用户汇报时说清楚这次只是预演

## file upload

一个 multipart POST 把元信息和文件内容一次发完，CLI 边读边发，网关切片转发给文件管理，服务端完整写入后才返回成功。

```bash
unc file upload ./report.pdf /volume1/docs/ --format json           # REMOTE_PATH 以 / 结尾：放进目录
unc file upload ./report.pdf /volume1/docs/report-v2.pdf --format json
unc file upload ./report.pdf /volume1/docs/ --on-conflict replace --yes --format json
unc file upload ./big.iso /volume1/iso/big.iso --verify --stream-timeout 1800 --format json
unc file upload ./report.pdf /volume1/docs/ --dry-run --format json # 只发元信息，服务端预演
```

- `LOCAL_FILE` 是本机上的普通文件；`REMOTE_PATH` 是 NAS 上的绝对路径
- 同名文件：默认 `--on-conflict rename`（服务端自动改名，看返回的 `data.stat.path` 才知道最终文件名）；
  `skip` 跳过；`replace` 覆盖，**需用户同意后加 `--yes`**（取值与 `cp` / `mv` 相同）
- 成功看 `data.bytes_written` 是否等于文件大小
- `--verify` 先算本地 SHA-256 一并发给服务端核对；大文件要多读一遍，但能确认内容完整
- **没有断点续传**：中途失败（断网、超时）后重跑同一命令从头上传，服务端不会保留半截文件；不要去找临时文件
- 大文件上传时间长，按带宽放宽 `--stream-timeout`；网关侧总超时 30 分钟，经 UGLink 中继传多 GB 文件前先估带宽；
  `--timeout` 不作用于上传
- `--dry-run` 只发元信息、不传内容，预演把关很松（目标目录不存在也返回成功），不能拿它判断能否上传
- 报 `broken pipe` / `connection reset` 并提示「服务端在收完文件前关闭了连接」时，是服务端拒绝了这次上传，
  检查目标路径、权限与剩余空间，不要原样重试

## file download

```bash
unc file download /volume1/docs/report.pdf --format json            # 存到当前目录，沿用远端文件名
unc file download /volume1/docs/report.pdf ./downloads/ --format json
unc file download /volume1/docs/report.pdf ./report.pdf --force     # 覆盖本地已有文件
unc file download /volume1/iso/big.iso ./big.iso --continue         # 续传：从本地文件末尾接着下
unc file download /volume1/docs/a.txt -                             # 原始字节写到 stdout，没有 JSON 信封
```

- 本地已有同名文件时**默认拒绝**：问用户是覆盖（`--force`）还是续传（`--continue`）
- 中途失败时已写入的部分会保留，错误信息里给出字节数——**按提示加 `--continue` 续传，不要删掉重下**
- 成功时 `data` 是 `{path, local_path, offset, bytes_written, eof}`（数字是 JSON 数字）；`warnings` 里提示
  「没有标记 eof」时，告诉用户文件可能不完整，可用 `file md5sum` 与本地校验对比
- 只想看文本内容时用 `file cat`，不必落盘
- 注意区分：`unc file download` 是 NAS → 本机；`unc download create` 是让 NAS 自己去下载一个 URL

## file tag

Tag 命令走同一 UDS 上的 `filemgr.Filemgr` 服务。

### 标签管理

```bash
unc file tag list --format json
unc file tag list --user-id 1001 --format json
unc file tag add 重要 --color '#FF4D4F' --shortcut 1 --format json
unc file tag get 1 2 --format json
unc file tag get 1 2 --id --format json
unc file tag get 重要 归档 --name --format json
unc file tag delete 1 2 --dry-run
unc file tag delete 1 2 --yes --format json
```

- `tag get` 默认按 ID 解释位置参数；`--id` 可显式声明 ID 模式，`--name` 切换为名称模式，两者不能同时使用。
- `tag add` 的 `--color` **必填**，格式 `#RRGGBB`。用户没指定颜色时替他选一个（如 `#FF4D4F`），不要省略：
  服务端不接受空颜色（1005 `Parameter error!`），CLI 在本地就会拒绝；`--dry-run` 同样拒绝。
- `tag list` 默认从登录信息读取用户 ID；缺失时显式传 `--user-id`。

### 文件标签

```bash
# 两者都调用 filterTag，按标签列出文件路径
unc file tag filter 1 --path /volume1/photo -R --user-name demo --format json
unc file tag file list 1 --path /volume1/photo -R --user-name demo --format json

# 查询文件已有标签
unc file tag file get /volume1/test/a.txt /volume1/test/b.txt --user-id 1001 --format json

# 给多个文件添加或删除同一个标签
unc file tag file add 1 /volume1/test/a.txt /volume1/test/b.txt --format json
unc file tag file delete 1 /volume1/test/a.txt /volume1/test/b.txt --dry-run
unc file tag file delete 1 /volume1/test/a.txt /volume1/test/b.txt --yes --format json
```

**位置参数先写 `TAG_ID`**：`tag file list` / `tag filter` / `tag file add` / `tag file delete` 的第一个参数都是标签 ID
（来自 `tag list`），不是路径。两个方向别搞反：

| 要做的事 | 命令 |
|----------|------|
| 某个文件有哪些标签 | `unc file tag file get PATH...` |
| 带某个标签的文件有哪些 | `unc file tag file list TAG_ID... [--path DIR -R]` |

把路径放在 `TAG_ID` 的位置会报「TAG_ID 必须是大于 0 的整数」，错误里会给出该用的命令。

`filterTag` 是流式方法，结果位于 `entries[]`，每项为 `{"value":"PATH"}`。
不传 `--path` 表示不限搜索范围；`--recursive` 只能与 `--path` 联用。

`tag add`、`tag delete`、`tag file add`、`tag file delete` 支持 `--dry-run`；
其他查询请求没有 `is_dry_run` 字段。

## 统一试运行

`--dry-run` 优先使用已支持的服务端预演，发送 `is_dry_run=true`，需要登录、联网但无需 `--yes`。
`ls-root`、`quota get`、Tag 查询/筛选不支持服务端预演，使用本地预览。
JSON 输出含 `dry_run: true`，table/raw 在 stderr 标明预演。
服务端明确声明方法或流不支持时回退本地计划并标注 warnings；权限、网络及普通业务失败直接报错，预演通过不保证真实执行成功。

## 超时

| 参数 | 作用范围 |
|------|----------|
| `--timeout` | 一元请求（默认 30 秒），`cat` 按每块计时 |
| `--stream-timeout` | `ls` / `find` / `du` / `upload` / `download` / `tag filter` / `tag file list`（默认 0 = 不限） |

`--stream-timeout` 是 `file` 命令组的参数，不是全局参数。

**流式命令明显更慢**：真机上 `ls -R`、`find`、`search title -R` 实测 3–50 秒（`search title --keep -R` 一次 49.9 秒），
目录越大越久。脚本或 Agent 调用时：

- 给流式命令加 `--stream-timeout`（如 120），并让外层（宿主 shell 工具）的超时比它更长，否则外层先杀进程、什么也拿不到
- 只给 `--timeout` 不会限制流式命令，CLI 会在 stderr 提示 `--timeout 只作用于一元请求`
- 超时后报「超过 --stream-timeout（N 秒）仍未收完」：已收到的部分不是完整结果。调大 `--stream-timeout`，
  或缩小范围（更深的子目录、去掉 `-R`、加 `--limit`）后重试

## 错误处理

错误文案自带可操作提示，Agent 应据此决定下一步：

优先读结构化字段（`error_detail` / `compatibility_hint` / `warnings`，见「固件差异」），
只有响应里没有这些字段时才回落到文案匹配：

| 提示包含 | 含义 | 处理 |
|----------|------|------|
| `token 可能已失效` | Unauthenticated | 执行 `unc auth login --force` |
| `未启用开放 CLI 通道` | 固件不支持 `/ugreen/opencli/v1` | 停止重试，提示用户检查或升级固件 |
| `该方法在当前 NAS 上不可用` | Unimplemented | 停止重试；跑 `unc doctor` 拿到组件版本后再告知用户，不要编造目标版本 |
| `无权限访问` | PermissionDenied | 检查当前账户及共享目录权限 |
| `路径不存在` | NotFound | 先 `unc file ls` 确认路径 |
| `存储卷的根目录，不是共享文件夹` | 访问了 `/volume1` 这类卷根 | `unc file ls-root --root shared` 拿到共享路径后再访问 |
| `超过 --stream-timeout` | 流式命令超时，结果不完整 | 调大 `--stream-timeout` 或缩小范围 |
| `响应流被中断` | 流式响应截断 | 结果不完整，重试；不要当作正常结果 |
| `非 UTF-8` | 文件名编码不合法 | 服务端数据问题，需上报 |

每条错误都带 `[request_id=...]`，上报问题时附上。

## 常用流程

```bash
# 1. 确认登录
unc auth status --format json

# 2. 浏览：先拿到共享文件夹，再进具体目录
unc file ls-root --root shared --format json
unc file ls /volume1/photo --format json

# 3. 查元数据
unc file stat /volume1/photo/a.jpg --format json

# 4. 危险操作：先预览，用户确认后执行；记下回收站路径以便恢复
unc file rm /volume1/photo/a.jpg --dry-run
unc file rm /volume1/photo/a.jpg --yes --format json | jq -r '.items[0].data.receipt.final_path'
```
