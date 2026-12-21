# download 产品参考（protobuf 通道）

NAS 下载中心命令组，走 protobuf 开放 CLI 通道
（`POST /ugreen/opencli/v1/ugreen.downloadserv.internal.grpc/download.DownloadService/{method}`），
请求与响应都是 pb 编码。

socket 与 `file`、`docker` 都不同（`ugreen.downloadserv.internal.grpc`），
访问令牌需要单独授予这些方法的权限节点。

`unc download` 使用 `~/.unc/auth.json` 中的登录态。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`download create`](#download-create) | `CreateDownload` | 创建下载任务，返回 task_id |
| [`download ls`](#download-ls) | `BatchGetDownloadTask` | 列出全部任务（含已完成）及进度 |
| [`download status`](#download-status) | `BatchGetDownloadTask` | 查询一个或多个指定任务的进度 |
| [`download pause`](#pause--resume--retry--rm) | `PauseDownloadTask` | 暂停任务 |
| [`download resume`](#pause--resume--retry--rm) | `ResumeDownloadTask` | 继续已暂停的任务 |
| [`download retry`](#pause--resume--retry--rm) | `ForceStartFailedDownloadTask` | 重新开始失败的任务 |
| [`download rm`](#pause--resume--retry--rm) | `RemoveDownloadTask` | 移除任务（保留已下载文件，需 `--yes`） |

下面这些用户请求 CLI 做不到，直接说明并请他们去 NAS 下载中心界面操作：

- 按 URL 反查 task_id（可以 `download ls` 后按 `file_name` / `save_directory` 自己找）
- 批量创建（只能自己循环调 `create`，每次一个 URL）

`ls` / `status` 需要下载中心有 `BatchGetDownloadTask`。没有它的旧版本上两者都报「方法在当前 NAS 上不可用」
（`compat_method_not_provided`），请用户到应用中心更新下载中心；不要反复重试。

## Agent 规范

1. 始终加 `--format json`
2. **`create` 前先确认**：执行前向用户确认 URL 与保存目录，尤其是大文件或磁力链。建错的任务可以
   `download rm <task_id> --yes` 移除（已下载的部分文件会保留在 NAS 上）
3. **记下 `task_id`**：`status` 要用它；丢了可以 `download ls` 找回
4. 轮询要有节制：`create` 之后隔几秒再查第一次，之后按剩余时间放宽间隔，
   不要写紧凑的忙轮询——token 有每分钟请求额度
5. `--dry-run` 使用本地预览，服务端请求不支持预演。

`create` 是写操作，但当前 CLI 不强制要求 `--yes`；在用户已授权的 URL 和保存目录范围内执行。
若必要信息或授权范围仍不明确，先补齐，不能把加 `--yes` 当作用户授权。
`status` 是普通只读查询，不需要 `--yes`。

## 输出结构

一元调用且非扇出，信封是 `data` 而不是 `items[]`：

```json
{
  "success": true,
  "action": "/download.DownloadService/CreateDownload",
  "data": { "task_id": "10086", "task_status": "TASK_STATUS_NOT_STARTED" }
}
```

### 编码陷阱

1. **`task_id` 是 uint64，渲染成 JSON 字符串**：`"10086"` 而不是 `10086`。
   传回 `download status` 时原样传字符串即可
2. **`total_bytes` 是 int64，`downloaded_bytes` / `download_speed_bytes_per_second` /
   `remaining_seconds` 是 uint64** —— 全部渲染成字符串。混合符号意味着
   **`total_bytes` 可能是负数**（服务端还不知道文件大小时），算百分比前先判断
3. **`progress_percent` 是 float，渲染成 JSON 数字**（0–100），不是字符串。
   优先用它而不是自己拿字节数去除
4. **`saved_path` 与 `file_name` 只有在 `task_status == "TASK_STATUS_COMPLETED"`
   时才保证有值**。在此之前读到空串是正常的，**不要据此判定任务失败**

## download create

```bash
unc download create https://example.com/ubuntu.iso --format json
unc download create https://example.com/big.zip --dir /volume1/downloads --format json
unc download create 'magnet:?xt=urn:btih:...' --format json
```

URL 支持 HTTP / HTTPS / FTP / magnet / thunder / ed2k。**磁力链等带 `?` `&` 的 URL
必须用单引号包起来**，否则 shell 会把它拆开。

`--dir` 省略时落到该用户的默认下载目录。**该用户没有默认下载目录时创建会失败**
（`FailedPrecondition … default download directory is unavailable`，提示里写着用 `--dir`）：
问用户保存到哪个已存在的目录，再带 `--dir` 重建，不要自己挑目录。

响应 `data`：`task_id`(str)、`task_status`。刚创建时通常是 `TASK_STATUS_NOT_STARTED`
或 `TASK_STATUS_FETCHING_METADATA`（磁力链要先取元数据）。

**把 `task_id` 记下来并告诉用户**，这是之后唯一能找回这个任务的凭据。

## download status

```bash
unc download status 10086 --format json
unc download status 10086 10087 --format table     # 一次查多个
```

响应在 `data.tasks[]` 里（**数组**，按给出的 ID 顺序；单个 ID 取 `.data.tasks[0]`）。
任何一个 ID 不存在，整条命令失败、不返回部分结果。每个元素的字段：

| 字段 | JSON 类型 | 说明 |
|------|-----------|------|
| `task_id` | str | uint64 |
| `task_status` | str | 见下方状态表 |
| `total_bytes` | str | int64，**未知时可能为负** |
| `downloaded_bytes` | str | uint64 |
| `download_speed_bytes_per_second` | str | uint64，B/s |
| `progress_percent` | num | float，0–100 |
| `remaining_seconds` | str | uint64，预计剩余秒数 |
| `save_directory` | str | 保存目录 |
| `file_name` | str | **完成前可能为空** |
| `saved_path` | str | **完成前可能为空** |
| `completed_at_unix_seconds` | str | int64，未完成时为 0 |

### 状态取值

| `task_status` | 含义 | 是终态吗 |
|---------------|------|----------|
| `TASK_STATUS_UNSPECIFIED` | 未知 | 否 |
| `TASK_STATUS_NOT_STARTED` | 排队中 | 否 |
| `TASK_STATUS_FETCHING_METADATA` | 取元数据（磁力链常见） | 否 |
| `TASK_STATUS_DOWNLOADING` | 下载中 | 否 |
| `TASK_STATUS_CHECKING` | 校验中 | 否 |
| `TASK_STATUS_PAUSED` | 已暂停 | 否，用 `download resume` 继续 |
| `TASK_STATUS_COMPLETED` | 完成 | **是** |
| `TASK_STATUS_FAILED` | 失败 | **是** |

轮询的退出条件是 `COMPLETED` 或 `FAILED`。看到 `PAUSED` 要停止轮询并告诉用户，用户要继续时
`download resume <task_id>`；`FAILED` 的任务用户想再试时 `download retry <task_id>`。

## pause / resume / retry / rm

```bash
unc download pause 10086 10087 --format json   # → data.skipped_task_ids：ZIP 任务不支持暂停，被跳过，不算失败
unc download resume 10086 --format json        # 只表示重新进入调度队列；对未暂停的任务也回成功但不起作用
unc download retry 10086 --format json         # 只处理 TASK_STATUS_FAILED 的任务；对其他状态也回成功但不起作用
unc download rm 10086 --dry-run
unc download rm 10086 --yes --format json      # 任务从列表移除，已下载的文件保留
```

⚠️ **协议把空的任务列表当作「全部任务」**。CLI 因此要求要么给出 TASK_ID，要么显式写 `--all`：

- 用户说的是某个 / 某几个任务 → 写 ID，**绝不用 `--all`**
- 只有用户明确说「全部暂停」「全部继续」「把失败的都重试」「清掉所有未完成的」时才用 `--all`，
  并在执行前复述影响范围（`rm --all` 移除全部**未完成**任务）

⚠️ **`pause` 只能暂停下载中、排队中的任务**。点名了 `COMPLETED` 或 `FAILED` 的任务时：

- 整条命令失败：`success: false`，`FailedPrecondition`（HTTP 400），报错文本形如
  `有不可暂停的任务，已跳过任务 ID：[40]`——被拒的 ID 只在报错文本里，不在 `skipped_task_ids`
- **同一批里可暂停的任务仍然被暂停了**：失败后先 `download status` 核对每个任务，不要原样重试，
  也不要告诉用户「都没暂停」
- 用户要暂停的任务已经完成或失败时，直接告诉用户它已结束，不需要暂停
- 已暂停的任务再 `pause` 回成功；`pause --all` 自动略过已完成 / 已失败的任务，不会因此报错

`resume` / `retry` 不会这样报错：对状态不符的任务（如已完成的）照样回 `success: true`，但什么都不做。
所以它们成功后都要继续用 `download status` 确认真的在下载。`rm` 之后该 task_id 再查会是 `NotFound`。

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| 「该 NAS 未启用开放 CLI 通道」（HTTP 404） | 网关没开 | 停止重试，提示用户检查固件 |
| `Unimplemented` / `unknown service` | 固件没部署 downloadserv | 停止重试，提示用户升级 |
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `NotFound`（查任务时） | 某个 task_id 不存在（整条命令失败） | 用 `download ls` 核对；确认 id 是否抄错 |
| `FailedPrecondition`（`pause` 时，`有不可暂停的任务，已跳过任务 ID：[…]`） | 点名的任务里有已完成或已失败的 | 同批可暂停的任务已暂停；用 `download status` 核对，别原样重试 |
| `InvalidArgument`（建任务时） | URL 格式不支持 | 检查协议前缀，不要重试同一个 URL |

## 常用流程

**下载并等待完成**（这是最典型的用法）：

```bash
# 1. 建任务，记下 task_id
unc download create https://example.com/ubuntu.iso --format json
# → {"data": {"task_id": "10086", "task_status": "TASK_STATUS_NOT_STARTED"}}

# 2. 轮询，直到 COMPLETED 或 FAILED
unc download status 10086 --format json
```

轮询节奏建议：第一次隔 5 秒，之后根据 `remaining_seconds` 调整——剩余时间长就查得稀疏些。
**不要每秒查一次**，token 有每分钟请求额度，打满会被限流。

完成后从 `data.tasks[0].saved_path` 拿到落盘路径，可以接着用 `unc file download <saved_path>`
取回本机（`file stat` / `md5sum` 在部分固件上不开放）。

## download ls

```bash
unc download ls --format json
unc download ls --format table
```

列出当前用户权限范围内的全部任务（含已完成），`data.tasks[]` 字段同 `download status`；没有任务时为空数组，
一次返回全部、没有分页。用户问「下载中心现在有哪些任务、下到多少了」就用它。
