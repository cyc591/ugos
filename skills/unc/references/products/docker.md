# docker 产品参考（protobuf 通道）

NAS Docker 套件命令组（10 个只读查询 + 10 个写操作），走 protobuf 开放 CLI 通道
（`POST /ugreen/opencli/v1/ugreen.dockerserv.internal.grpc/docker.Docker/{method}`），
请求与响应都是 pb 编码。

注意这与 `file` 走的是**不同的 socket**：`file` 在 `ugreen.filemgr.internal.grpc`，
docker 在 `ugreen.dockerserv.internal.grpc`。访问令牌按方法授予权限节点，
`file` 能用不代表 `docker` 能用。

`unc docker` 使用 `~/.unc/auth.json` 中的登录态。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`docker ps`](#docker-ps) | `ContainerList` | 列出容器 |
| [`docker images`](#docker-images) | `ShowLocalImage` | 列出本地镜像 |
| [`docker search`](#docker-search) | `SearchImage` | 搜索镜像仓库 |
| [`docker stats`](#docker-stats) | `GetAppUsage` | 应用中心应用的资源消耗（⚠️ 普通容器恒为 0） |
| [`docker logs`](#docker-logs) | `GetContainerLogs` | 容器日志（固定末 200 条） |
| [`docker compose ls`](#docker-compose-ls) | `GetComposeProjectList` | Compose 项目列表 |
| [`docker compose logs`](#docker-compose-logs) | `GetComposeProjectLogs` | Compose 项目聚合日志（整个项目最多 200 行） |
| [`docker compose start`](#docker-compose-生命周期) | `StartComposeProject` | 启动项目 |
| [`docker compose stop`](#docker-compose-生命周期) | `StopComposeProject` | 停止项目 |
| [`docker compose restart`](#docker-compose-生命周期) | `RestartComposeProject` | 重启项目 |
| [`docker compose delete`](#docker-compose-生命周期) | `DeleteComposeProject` | 删除项目 |
| [`docker port-check`](#docker-port-check) | `CheckPortOccupiedByContainer` | 端口是否被容器占用 |
| [`docker dir-check`](#docker-dir-check) | `CheckDirUsedByContainer` | 目录是否被容器使用 |
| [`docker gpu-check`](#docker-gpu-check) | `HasAppUsingDiscreteGPU` | 是否有应用占用独显 |

### 写操作

| 命令 | pb_method | 说明 | 入参可从查询命令得到 |
|------|-----------|------|---------------------|
| [`docker pull`](#docker-pull) | `PullImage` | 拉取镜像（异步，**不需要 `--yes`**） | 用户给出镜像名与标签 |
| [`docker start`](#docker-startstoprestart) | `StartContainer` | 启动容器（同步） | ✅ `docker ps` 的 `container_id` |
| [`docker stop`](#docker-startstoprestart) | `StopContainer` | 停止容器（同步） | ✅ |
| [`docker restart`](#docker-startstoprestart) | `RestartContainer` | 重启容器（同步） | ✅ |
| [`docker rebuild`](#docker-rebuild) | `RebuildContainerApp` | 重建容器应用 | ❌ |
| [`docker compose up`](#docker-compose-up) | `CreateComposeProject` | 创建 Compose 项目 | ❌ |
| [`docker compose start`](#docker-compose-生命周期) | `StartComposeProject` | 启动项目 | ✅ |
| [`docker compose stop`](#docker-compose-生命周期) | `StopComposeProject` | 停止项目 | ✅ |
| [`docker compose restart`](#docker-compose-生命周期) | `RestartComposeProject` | 重启项目 | ✅ |
| [`docker compose delete`](#docker-compose-生命周期) | `DeleteComposeProject` | 删除项目 | ✅ |

**除 `pull` 外全部需要 `--yes`，先用 `--dry-run` 预览。**

`rebuild` 与 `compose up` 的入参推导不出来（见下）；容器启停只需要 `container_id`，Compose 的四个生命周期
命令只需要 `project_name`，它们都在查询命令的输出里。

⚠️ **它们的入参你推导不出来。** `app_id`、项目路径、各项 `--param` 的合法取值，
以及既有项目的 compose YAML，都是应用中心内部约定——**在 `docker ps`、`docker images`、
`docker compose ls` 的输出里都找不到**。

所以规则是：**参数必须由用户提供，或让用户从 NAS 的 Docker 界面里抄给你。绝对不要自己编。**
用错参数的后果是应用以错误配置重建，或者既有项目被覆盖。

如果用户只说「帮我重建 xxx」而没给参数，正确的回应是**问他要参数**，
而不是从 `docker ps` 里挑个名字当 `app_id` 试一把。

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. 枚举参数**只接受小写短名**（见下方取值表），不要拼 `CONTAINER_STATUS_RUNNING` 这类
   IDL 常量——CLI 会当场报错并列出合法取值
3. 可重复的筛选参数支持逗号或多次传参：`--status running,stopped` 等价于
   `--status running --status stopped`
4. 10 个查询命令是只读的，不需要 `--dry-run` / `--yes`；`start` / `stop` / `restart`、`rebuild`、
   `compose up/start/stop/restart/delete` 是写操作，**必须先 `--dry-run` 确认，再加 `--yes`**；
   `rebuild` 与 `compose up` 的参数只能来自用户。`pull` 只新增镜像，不需要 `--yes`
5. `--dry-run` 使用本地预览，服务端请求不支持预演。
6. `docker ps` 的 `--status` 与响应里的 `status` **不是同一套枚举**，见下

## 输出结构

这些命令都是**一元调用且非扇出**，所以信封是 `data` 而**不是** `items[]`：

```json
{
  "success": true,
  "action": "/docker.Docker/ContainerList",
  "data": { "result": [ /* ... */ ] }
}
```

取值路径：`.data.result[]`（`ps` / `images`）、`.data.projects[]`（`compose ls`）、
`.data.usages`（`stats`，是以 app_id 为 key 的 map）。

### 编码陷阱

1. **int64 / uint64 渲染成 JSON 字符串**，不是数字。受影响字段：
   `create_at`、`mem_used`、`image_size`、`net_recv_speed` 等。
   用 jq 比较大小要先 `tonumber`：`.data.result[] | select((.mem_used|tonumber) > 1e9)`
2. **double / float 渲染成 JSON 数字**：`cpu_used_percent`、`mem_used_percent`
3. **uint32 渲染成 JSON 数字**：`container_count`、`update_progress_percent`
4. **枚举渲染成全大写字符串**：`"CONTAINER_DETAIL_STATUS_RUNNING"`。
   `--format table` 会剥掉前缀显示成 `running`，但 JSON 里是完整常量名
5. `EmitUnpopulated` 开着，所以**空值字段也会出现**（空串、0、`[]`），
   不要用「字段存在」判断有值

### ⚠️ ContainerStatus 与 ContainerDetailStatus 是两套枚举

| 用途 | 枚举 | 取值 |
|------|------|------|
| `--status` **筛选**参数 | `ContainerStatus` | `running` / `stopped` |
| 响应里的 `status` 字段 | `ContainerDetailStatus` | `CONTAINER_DETAIL_STATUS_` + `UPDATING` / `RUNNING` / `EXITED` / `RESTARTING` |

所以 `--status stopped` 筛出来的容器，响应里 `status` 是 `..._EXITED` 而不是 `..._STOPPED`。
不要拿响应值回填到筛选参数里。

## 枚举取值表

| 参数 | 命令 | 合法短名 |
|------|------|----------|
| `--status` | `docker ps` | `running` `stopped` |
| `--type` | `docker ps` | `general` `app` `project` |
| `--update-state` | `docker ps` | `available` `none` |
| `--sort-by` | `docker ps` | `create-time` `name` `status` |
| `--status` | `docker images` | `in-use` `unused` `error` |
| `--sort-by` | `docker images` | `name` `size` |
| `--status` | `docker compose ls` | `running` `abnormal` `exited` `failed` `operating` `creating` `updating` |
| `--sort-by` | `docker compose ls` | `create-time` `name` `status` |
| `--order` | 全部排序命令 | `asc` `desc` |
| `--protocol` | `docker port-check` | `tcp` `udp` |
| `--vendor` | `docker gpu-check` | `nvidia` `amd` `intel`（**必填**） |

除 `--vendor` 外，留空表示不筛选 / 用服务端默认，不是错误。
`gpu-check` 的 `--vendor` 是唯一的例外：服务端不接受未指定，实测返回
`InvalidArgument: gpu_vendor is required`，CLI 已在本地拦下。

## docker ps

```bash
unc docker ps --format json
unc docker ps --status running --format table
unc docker ps --type app --sort-by name --order asc --format json
unc docker ps --name nginx --page 1 --page-size 20 --format json
```

`--page` / `--page-size` 都为 0（默认）表示不分页。

响应 `data.result[]` 字段：`name`、`container_id`、`image_id`、`image_name`、`version`、
`project_name`、`application`、`status`、`create_at`(str)、`cpu_used_percent`(num)、`mem_used`(str)、
`port_mappings`(数组)。

**容器的 CPU / 内存以这里为准**，`docker stats` 只覆盖应用中心的应用。

`port_mappings[]` 每项：`host_ip`、`host_port`(num，0 表示未发布到宿主机)、`container_port`(num)、`protocol`；
IPv4 与 IPv6 绑定各占一项。⚠️ 只有运行中的容器返回端口，已停止的容器或旧版套件都是 `[]`，
不能据此判断没开端口。

## docker images

```bash
unc docker images --format table
unc docker images --status unused --sort-by size --order desc --format json
```

响应 `data.result[]` 字段：`image_id`、`image_name`、`image_version`、`image_size`(str)、
`image_describe`、`link_url`、`status`。

清理磁盘的典型用法：先 `--status unused --sort-by size --order desc` 找出最大的闲置镜像，
把结果告诉用户，**删除请他们去 NAS 界面操作**——CLI 没有删镜像的命令。

## docker search

```bash
unc docker search nginx --format json
unc docker search redis --page 1 --page-size 10 --format json
```

搜的是**远端镜像仓库**，不是本地。响应 `data.search_image[]` 字段：`name`、`description`、
`star_count`、`is_official`、`is_automated`、`link_url`；外层还有 `page`、`page_size`、`count`。

## docker stats

```bash
unc docker stats --format json                               # 应用中心的全部应用
unc docker stats com.ugreen.docker.openlist --format json    # ID 取 docker ps 的 application 字段
```

⚠️ **使用限制**：

1. 只统计应用中心托管的应用；手工创建的容器、自建 Compose 项目不在其中
2. 不校验参数：容器名、拼错的名称都原样作为 key 返回全 0，不报错
3. 不带参数只列应用中心的应用，没有时为 `{}`

查容器资源用 `docker ps` 的 `cpu_used_percent` / `mem_used`。

响应 `data.usages` 以 app_id 为 key，每项：`cpu_used_percent`(num)、`mem_used`(str)、`mem_used_percent`(num)、
`net_recv_speed`、`net_send_speed`、`disk_read_speed`、`disk_write_speed`（均为 str，单位 B/s）。

## docker logs

```bash
unc docker logs c0ffee1234567890 --format json
unc docker logs c0ffee1234567890 --raw --format json
```

**服务端固定返回最近 200 条**，没有 follow、行数或时间范围参数。要看更早的日志，
CLI 做不到，请用户去 NAS 界面。

`--raw` 保留 ANSI 转义等原始内容；默认已清洗，适合直接读。
`--format json` 时日志在 `data.logs`，一个多行字符串；`--format raw` / `table` 直接输出日志文本，
给用户看日志时用 `--format raw`。注意 `--raw` 与 `--format raw` 是两回事。

`CONTAINER_ID` 用 `docker ps` 里的 `container_id`（完整值，不是表格里截断的 12 位）。

## docker compose ls

```bash
unc docker compose ls --format table
unc docker compose ls --status running --format json
unc docker compose ls --update-available --format json     # 只看有可更新镜像的
unc docker compose ls --app-only --sort-by name --format json
```

`--update-available` 是**三态**的：不写 = 不筛选；`--update-available` = 只看有更新的；
`--update-available=false` = 只看没有更新的。不要用不写来表达「只看没更新的」。

响应 `data.projects[]` 字段：`project_name`、`project_path`、`status`、`container_count`(num)、
`running_container_count`(num)、`config_file_missing`(bool)、`created_at`（`2006-01-02 15:04:05` 格式的字符串）、
`containers[]`、`application_id`、`update_progress_percent`(num)、`image_update_available`(bool)。
外层还有 `data.original_total`(str)，是**未经筛选**的项目总数。

## docker compose logs

```bash
unc docker compose logs blog --format raw      # 直接输出日志文本
unc docker compose logs blog --format json     # 日志在 data.logs
```

Compose 日志服务端不清洗，文本里可能带 ANSI 颜色转义。

返回项目下全部容器的聚合日志，一次性给出，不持续推送。**200 行是整个项目的总上限**，不是每个容器各 200 行；
某个容器的日志不够看时改用 `unc docker logs <container_id>`。

## docker port-check

```bash
unc docker port-check 8080 --format json
unc docker port-check 53 --protocol udp --format json
```

响应 `data`：`occupied`(bool)、`container_name`、`container_id`。
只检查 **Docker 容器**占用，宿主机上其他进程占的端口查不出来——`occupied: false`
不等于端口一定可用。

## docker dir-check

```bash
unc docker dir-check /volume1/docker/jellyfin --format json
```

响应 `data.used`(bool)。删目录前的预检用它，但同样只覆盖 Docker 容器的挂载。

## docker gpu-check

```bash
unc docker gpu-check --vendor nvidia --format json
```

响应 `data.has_app_using_discrete_gpu`(bool)。

**`--vendor` 必填**（`amd` / `intel` / `nvidia`），漏写会在本地直接报错。一次只能查一个厂商，要查多个就分别调用。
CLI 没有能查出显卡厂商的命令，不知道时先问用户。

## docker pull

```bash
unc docker pull nginx:latest --format json
unc docker images --name nginx --format json     # 确认镜像已出现、status 为 completed
```

- 镜像引用**必须带版本标签**（`nginx:latest`、`library/redis:7.2`）或摘要（`nginx@sha256:…`），
  不带标签会在本地报错。用户只说「拉个 nginx」时，问他要哪个标签，或明确告诉他用 `latest`
- **异步**：成功只表示拉取任务已提交，不代表镜像已经落地；用 `docker images` 轮询到 `IMAGE_DOWNLOAD_STATUS_COMPLETED`。
  拉取失败有两种表现，都要认：条目变成 `IMAGE_DOWNLOAD_STATUS_FAILED`（镜像不存在时，条目会一直留着，CLI 删不掉，
  请用户在 Docker 界面删除），或 `downloading` 条目直接消失（NAS 连不上镜像仓库时）
- 只新增镜像、不改动已有容器，不需要 `--yes`；但会占用磁盘与带宽

## docker start/stop/restart

```bash
unc docker stop c0ffee123456 --dry-run
unc docker stop c0ffee123456 deadbeef9876 --yes --format json
unc docker start c0ffee123456 --yes --format json
unc docker restart c0ffee123456 --yes --format json
```

- `CONTAINER_ID` 用 `docker ps` 返回的 `container_id`，可以给多个；输出**总是 `items[]`**，逐项看 `success`
- **同步**：命令成功即容器已启动 / 已停止 / 已重启（与 Compose 生命周期的异步回执不同）
- 会中断或拉起服务，需要用户同意后加 `--yes`
- 属于 Compose 项目的容器，优先用 `docker compose stop/start` 管理整个项目
- **`stop` 不幂等**：对已经停止的容器会失败（`the container is already closed and cannot be closed again`）。
  这不代表出了问题——先用 `docker ps` 看 `status`，已是 `CONTAINER_DETAIL_STATUS_EXITED` 就不用再停；`start` 对运行中的容器则直接成功
- ⚠️ 已知服务端问题：在部分 Docker 版本上这三个命令返回 `Unauthenticated (HTTP 401) … user information is required`，
  错误提示里写着「重新登录无法解决」。**不要让用户重新登录**，改用 `docker compose start/stop/restart` 操作所属项目，
  并告诉用户这是 NAS 端的问题

## docker rebuild

```bash
# 先预览，把请求给用户看
unc docker rebuild com.ugreen.docker.jellyfin --path /volume1/docker/jellyfin \
  --param TZ=Asia/Shanghai --dry-run --format json

# 用户确认后执行
unc docker rebuild com.ugreen.docker.jellyfin --path /volume1/docker/jellyfin \
  --param TZ=Asia/Shanghai --param-path MEDIA=/volume1/media --yes --format json
```

- `APP_ID` 是应用中心的完整应用 ID（`com.ugreen.docker.<名称>`），不是 Compose 项目名；`--path` 可省略
- **同步**：成功返回时容器已重建并在运行（容器 ID 会变），不用轮询
- 应用有安装参数时（`unc app get APP_ID` 的 `install_parameters`），不要省略参数或凭猜测填写——省略时服务端是否沿用原值未经验证

参数写法（三个便捷 flag + 一个兜底，`--params-json` 与前三个互斥）：

| flag | 用于 |
|------|------|
| `--param KEY=VALUE` | 普通参数 |
| `--param-path KEY=VALUE` | 路径类参数 |
| `--param-multi KEY=V1,V2` | 多值参数 |
| `--params-json '[{"key":"K","value":"V","p_type":"path"}]'` | 完整结构，`p_type` 用小写短名 |

`KEY=VALUE` 只在第一个 `=` 处切分，值里可以再含 `=`。参数列表允许为空。

响应 `data` 是空对象 `{}`——成功与否看退出码与是否报错，不要去里面找字段。
重建后用 `unc docker ps --name <app>` 核对状态。

**实测错误特征**（2026-08-27 真机验证）：`app_id` 不存在时返回

```
Internal (HTTP 500) /docker.Docker/RebuildContainerApp: Failed to rebuild container app: record not found
```

注意它是 `Internal` 而不是 `NotFound`——**看到 `record not found` 说明 `app_id` 写错了，
不要重试**，回去向用户核对。

## docker compose up

```bash
unc docker compose up --name blog --path /volume1/docker/blog \
  --from-file ./docker-compose.yml --dry-run --format json

unc docker compose up --name blog --path /volume1/docker/blog \
  --from-file ./docker-compose.yml --run --yes --format json
```

YAML 来源三选一：`--from-file`（最常用）、`--content`（内联文本）、管道。
都没给会报错，不会发空 YAML。

`--run` 创建后立即启动，`--latest-images` 拉取最新镜像。

**`--path` 必须是已经存在的目录**，否则返回 `InvalidArgument … project_path must refer to an existing directory`；
目录不存在时先 `unc file mkdir <path>` 建好（同样先向用户确认路径）。

**先 `unc docker compose ls` 同时核对名称和 PATH 列**：

- **同名**项目已存在：服务端拒绝，`Internal … Err - code: 2054, message: Project name already exists`，不会覆盖
- **换了名字、目录却是别的项目在用的**：创建**成功**，并**静默覆盖**那个项目的 `docker-compose.yaml`——
  两个项目从此指向同一个文件。这是真正的风险：不要复用已有项目的目录

不加 `--run` 也会创建容器（处于停止状态）。响应 `data` 同样是空对象，建完用 `docker compose ls` 核对。

**实测错误特征**（2026-08-27 真机验证）：YAML 不合法时返回

```
Internal (HTTP 500) /docker.Docker/CreateComposeProject: failed to create compose project: Err - code: 2040, message: Invalid configuration file
```

同样是 `Internal` 而不是 `InvalidArgument`。**看到 `code: 2040` 说明 YAML 有语法或结构问题，
不要重试同一份内容**；服务端在这一步失败时不会留下半成品项目（已实测确认）。

## docker compose 生命周期

```bash
unc docker compose start blog --dry-run --format json
unc docker compose start blog --yes --format json

unc docker compose stop blog --yes --format json
unc docker compose restart blog --yes --format json

unc docker compose delete blog --dry-run --format json
unc docker compose delete blog --yes --format json
unc docker compose delete blog --delete-images --yes --format json
```

`PROJECT` 用 `docker compose ls` 返回的 `project_name`，这个值是可以查出来的，
**不要自己编**。

### ⚠️ 四个都是异步的

服务端只回执"请求已受理"就返回，**响应体是空对象 `{}`**。收到成功响应
**不代表操作已经完成**。

要确认结果，轮询 `compose ls`：

```bash
unc docker compose stop blog --yes --format json
unc docker compose ls --name blog --format json | jq -r '.data.projects[0].status'
# COMPOSE_PROJECT_STATUS_OPERATING → 还在处理
# COMPOSE_PROJECT_STATUS_EXITED    → 已停
```

处理中的状态是 `..._OPERATING`。看到它就继续等，别重复发同一个请求。

轮询不只是为了等：`delete` 在被服务端拒绝时也返回 `success: true`（见下），
**只有轮询能区分"已受理"和"被静默拒绝"**。

### 各命令的语义

| 命令 | 效果 | 可逆吗 |
|------|------|--------|
| `start` | 启动已存在的项目 | 是（`stop` 停回去） |
| `stop` | 停止运行中的项目，**容器与项目记录都保留** | 是（`start` 再启） |
| `restart` | 重启，期间服务短暂中断 | — |
| `delete` | 执行 compose down 并**删除项目记录** | **否** |

`delete` 的两个约束：

1. **应用中心管理的项目删不掉，而且是静默的** —— `compose ls` 里带 `application_id`
   的那些，服务端会忽略删除请求，**但仍然返回 `success: true`、空 body、退出码 0**，
   与真正删成功的响应一模一样。

   ```bash
   # 这两条的响应完全相同，但一个真删了、一个什么都没发生
   unc docker compose delete 普通项目 --yes    → {"success": true, "data": {}}   # 已删除
   unc docker compose delete firefox --yes    → {"success": true, "data": {}}   # 没删掉
   ```

   所以**绝对不能凭返回值向用户报告"已删除"**。必须删完轮询 `compose ls` 确认项目
   真的消失了；项目还在 = 没删掉，这类项目要引导用户去 NAS 的应用中心卸载。
   **不存在的项目**同样返回 `success: true`（2026-10-10 实测），名字拼错也不会报错。
2. `--delete-images` 会连带删除该项目使用、且**没有被其他项目引用**的镜像。
   默认不删。删了要重新拉取，执行前跟用户确认。

删除前先 `unc docker compose ls --name <PROJECT>` 核对要删的是哪一个：
CLI 没有恢复接口。运行中的项目会被先停止，约 2–3 秒后项目与容器一起消失；
**项目目录里的 `docker-compose.yaml` 保留**，用户要清理目录时用 `unc file rm`（先确认）。

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| 「该 NAS 未启用开放 CLI 通道」（HTTP 404） | 网关没开 | 停止重试，提示用户检查固件版本 |
| `Unimplemented` / `unknown service` | 该固件没部署 dockerserv，或版本太老 | 停止重试，提示用户升级 |
| HTTP 424 `app_not_available` | Docker 未安装、未运行、版本过旧，或开放 CLI 权限没有注册成功 | 在应用中心确认 Docker 已安装并在运行，检查是否有更新；仍失败时重启套件，或运行 `unc doctor` |
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `Unauthenticated` | token 失效 | `unc auth login --force` |

**docker 的权限与 file 的是分开的。** 用户已经能跑 `unc file ls` 不代表
`unc docker ps` 就有权限；第一次报 `PermissionDenied` 时直接把缺的方法告诉用户，
不要换命令重试。

## 能力边界

以下容器信息 **CLI 没有任何命令能查到**，用户问起时直接说明，请他去 NAS 的 Docker 界面查看，
不要拿别的命令拼凑答案，也不要猜：

| 查不到的信息 | 说明 |
|-------------|------|
| 挂载卷 | `docker ps` 不返回挂载；`dir-check` 只能反查某个目录是否被容器占用 |
| 环境变量 | 无接口 |
| 重启策略 | 无接口 |
| 网络模式 | 无接口 |
| 健康检查 | 无接口；`status` 只有运行 / 退出 / 重启中 / 更新中 |
| 普通容器的网络 / 磁盘 IO 速率 | `docker stats` 只覆盖应用中心的应用，传普通容器名只会得到全 0 |

端口映射可以查：见 [docker ps](#docker-ps) 的 `port_mappings`。

## 常用流程

**部署前预检**：

```bash
unc docker port-check 8096 --format json          # 端口有没有被占
unc docker dir-check /volume1/docker/app --format json   # 目录有没有被用
unc docker gpu-check --vendor nvidia --format json       # 独显有没有被占
```

**排查某个应用为什么卡**：

```bash
unc docker ps --name myapp --format json                 # 拿 container_id、status、CPU / 内存
unc docker logs <container_id> --format json             # 看最近 200 条日志
```
