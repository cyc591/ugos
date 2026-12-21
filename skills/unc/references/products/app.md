# app 产品参考（protobuf 通道）

NAS 应用中心命令组，走 protobuf 开放 CLI 通道
（`/ugreen/opencli/v1/ugreen.app.grpc/app.App/{method}`），请求与响应都是 pb 编码。

socket 是 `ugreen.app.grpc`，与 `file` / `docker` / `download` / `storage` 都不同，访问令牌需要单独授予这些方法的权限节点。
写操作要求 token 绑定的用户是**管理员**。

`unc app` 使用 `~/.unc/auth.json` 中的登录态。

## 命令索引

| 命令 | pb_method | 说明 | 需要 `--yes` |
|------|-----------|------|--------------|
| [`app ls`](#查询) | `DetailList` | 应用完整信息列表（无分页） | |
| [`app get APP_ID`](#查询) | `GetAppDetail` | 单个应用详情（含 `install_parameters`） | |
| [`app search KEYWORD`](#查询) | `Search` | 按关键词搜索 | |
| [`app status APP_ID...`](#查询) | `GetAppStatus` | 安装 / 运行 / 自启状态 | |
| [`app install APP_ID...`](#install--update--uninstall) | `InstallStream` | 安装，等到每个应用的终态 | ✅ |
| [`app update APP_ID...`](#install--update--uninstall) | `UpdateStream` | 更新到最新版本，等到终态 | ✅ |
| [`app uninstall APP_ID...`](#install--update--uninstall) | `UninstallStream` | 卸载，等到终态 | ✅ |
| [`app start APP_ID...`](#start--stop) | `Start` | 启动（同步） | ✅ |
| [`app stop APP_ID...`](#start--stop) | `Stop` | 停止（同步） | ✅ |

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. **应用 ID 不要猜**：用户说「装个相册」时先 `app search` 或 `app ls`，把候选 ID 给用户确认
3. 写操作先 `--dry-run` 把请求给用户看，同意后加 `--yes`
4. install / update / uninstall 会**等到每个应用的终态**才返回，按 `items[]` 逐项报告（不需要、也不要再加 `--wait`）
5. **超时、断线后不要重新提交**：断开不会取消已开始的操作，协议也没有幂等键，先 `app status` 复核
6. `--dry-run` 使用本地预览，服务端请求不支持预演。

## 查询

```bash
unc app ls --installed --format table
unc app ls --update-available --format json
unc app ls --id com.ugreen.photos --id com.ugreen.docker --format json
unc app get com.ugreen.photos --format json
unc app search photo --format json
unc app status com.ugreen.photos com.ugreen.docker --format json
```

取值路径：

```bash
unc app ls --installed --format json | jq -r '.data.apps[].brief.app_id'
unc app get com.ugreen.photos --format json | jq '.data.app.brief.install_status'
unc app status com.ugreen.photos --format json | jq '.data.status["com.ugreen.photos"]'
```

- 安装状态在 `brief.install_status`：`INSTALL_STATUS_NOT_INSTALLED` / `INSTALLED` / `NEED_UPDATE` / `NEED_REPAIR`
- 应用名在 `brief.name_i18n_map`（按语言码），版本在 `brief.installed_version.version` 与 `brief.cloud_version.version`
- `app get` 对不存在的应用返回错误（`not found app`），不是空结果
- `app search` 关键词最多 20 个字符；**搜不到端口应用与门户应用**，这时改用 `app ls` 再按名字筛
- `app status` 的 `run_state` 为空，或停在 `stage: APP_RUNNER_STAGE_FREE`（工作流已结束，真机会保留最后一次的状态），
  都**不表示失败**，看 `is_installed` / `is_running`
- **安装要给 `--path`**（安装卷，如 `/volume1`；`storage volume ls` 的 `mnt_path`）。不给时该项失败
  （`invalid install path []`），CLI 提示加 `--path`——按提示问用户装到哪个卷后重试，不要换应用 ID

## install / update / uninstall

```bash
# 安装：先预览，再执行；--path 指定安装卷（不给时真机上该项失败）
unc app install com.example.app --path /volume1 --dry-run
unc app install com.example.app --path /volume1 --yes --format json

# 指定安装参数（参数 key 来自 app get 的 install_parameters，值问用户）
unc app install com.example.app --path /volume2 --param PORT=8096 --yes --format json

# 更新（可一次多个，并行进行）
unc app update com.ugreen.photos --yes --format json

# 卸载；--clean 同时删除应用数据，不可恢复，必须单独征得用户同意
unc app uninstall com.example.app --yes --format json
```

命令走结果流：每个应用完成时服务端推一帧终态，全部完成才返回。**输出总是 `items[]`，每个应用一项，顺序与参数一致：**

```json
{"success": false, "action": "/app.App/InstallStream",
 "items": [{"path": "com.example.app", "success": true,
            "data": {"app_id": "com.example.app", "success": true, "error": null}},
           {"path": "com.example.other", "success": false,
            "error": "com.example.other 安装失败：not found com.example.other（错误码 4）"}]}
```

单个应用失败不影响同批其他应用；有任何一项失败时退出码非 0、顶层 `success` 为 false，逐项看 `items[]`。

| 失败项的 `error` 里写着 | 含义 | 该怎么做 |
|---|---|---|
| `invalid install path` + `请加 --path` | 没指定安装卷 | 问用户装到哪个卷（`storage volume ls`），加 `--path` 重试 |
| `错误码 7026` 等 + `正在执行其他工作流` | 该应用正在安装 / 更新 / 卸载 | `app status` 看 `run_state`，等它结束；不要立即重试 |
| `not allow same version update`（错误码 1000） | 已是最新版本 | 告诉用户无需更新 |
| `not found` / `run invalid` / `not_exist_app_info`（错误码 4） | 应用 ID 不存在 | 用 `app search` / `app ls` 确认 ID |
| `available space ... is less than required ...` | 安装卷剩余空间不足 | 转告用户清理空间或换卷 |
| `没有收到…终态` | 等待超时（`--wait-timeout`，默认 30m）、断线或被中断 | 操作可能仍在进行：**不要重复提交**，过一会儿 `app status` 复核 |
| `Code(1008)` 等，每项相同 | 整个请求在开始前被拒绝 | 按业务码处理（见下文），什么都没执行 |

服务端给出的原因原样放在 `error` 里，转告用户时照实说。

## start / stop

```bash
unc app stop com.ugreen.photos --dry-run
unc app stop com.ugreen.photos --yes --format json
unc app start com.ugreen.photos --yes --format json
```

- **同步**：返回即完成；已在运行时 start、未运行时 stop 都直接成功
- 可以给多个 APP_ID，输出总是 `items[]`
- `stop` 会中断该应用的服务，先确认用户知道影响

## 错误处理

应用中心的业务码直接作为 gRPC 状态码返回，CLI 在错误信息的括号里写明含义：

| 码 | 含义 | 该怎么做 |
|----|------|----------|
| `Code(1008)` | 需要管理员 | 告诉用户当前 token 不是管理员签发的，请管理员操作或重签 |
| `Code(1005)` | 参数不合法（ID 为空等） | 检查命令参数 |
| `Code(9997)` | NAS 系统未就绪 | 稍后再试 |
| `Code(1203)` | 体验账号受限 | 转告用户 |
| `Code(7020)` | 应用不存在 | 用 `app search` / `app ls` 确认 ID |
| `Code(1060)` | 端口冲突 | 转告用户，`docker port-check` 可帮助定位 |
| `Code(7022)`、`Code(7025)`–`Code(7031)`、`Code(7036)` | 应用正在执行其他工作流（start / stop） | 等它结束（`app status` 看 `run_state`），不要立即重试 |
| `Unimplemented`，`compatibility_hint` 指向应用中心 | 当前应用中心版本没有该方法 | 停止重试，告知用户需要更新系统固件（应用中心随固件更新） |
| install / update / uninstall 报 `method_not_provided`（424） | 应用中心版本还没有结果流方法 | 停止重试，告知用户需要更新系统固件 |
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |

## 常用流程

**「帮我装个 Jellyfin」**：

```bash
unc app search jellyfin --format json                 # 1. 找到应用 ID，给用户确认
unc app get <APP_ID> --format json                    # 2. 看 install_parameters，有必填参数就问用户
unc app install <APP_ID> --path <卷> --dry-run                 # 3. 问清安装卷，预览请求
unc app install <APP_ID> --path <卷> --yes --format json       # 4. 用户同意后执行，返回时已有结果
```

**「哪些应用能更新？都更新一下」**：

```bash
unc app ls --update-available --format json           # 列出来给用户确认要更新哪些
unc app update <APP_ID> [<APP_ID>...] --yes --format json
```

按 `items[]` 逐项告诉用户哪些更新成功、哪些失败及原因（如已是最新版本、空间不足）。
