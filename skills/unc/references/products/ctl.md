# ctl 产品参考（protobuf 通道）

NAS 控制面板命令组：用户与群组、硬件与电源配置、系统版本与更新状态。走 protobuf 开放 CLI 通道
（`/ugreen/opencli/v1/ugreen.ctlserv.internal.grpc/{service}/{method}`），请求与响应都是 pb 编码。

同一 socket 上有两个服务：用户、群组、UPS、系统版本在 `ctlserv.Internal`，风扇、蜂鸣器、CPU、LED、
zram、电源在 `ctlserv.Hardware`。访问令牌按方法授予权限节点，`unc doctor` 能用不代表 `unc ctl` 有权限。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`ctl user ls`](#ctl-user-ls) | `GetUgreenUserList` | 用户列表：uid、用户名、角色、群组、登录记录、过期状态 |
| [`ctl user create USERNAME`](#ctl-user-create) | `CreateUser` | 创建本地用户（**写操作，需确认**） |
| [`ctl group ls`](#ctl-group-ls) | `GetCreatedGroupList` | 用户自建的群组及成员（不含内置的 admin / users / ughomeusers） |
| [`ctl group add-member GID UID:用户名...`](#ctl-group-add-member) | `AddGroupMembers` | 向自建群组追加成员（**写操作，需确认**） |
| [`ctl hardware fan\|beep\|cpu\|led\|zram\|power\|ups`](#ctl-hardware) | `Get*Config` | 风扇模式、蜂鸣器、CPU 频率模式、LED、内存压缩、电源计划与硬盘休眠、UPS |
| [`ctl os identity`](#ctl-os) | `GetOsIdentity` | 设备型号与当前系统版本 |
| [`ctl os update-status`](#ctl-os) | `GetOsUpdateStatus` | 系统更新状态与可更新版本（只读，不触发更新） |

**旧版控制面板（1.19.0.0163）上 `hardware zram`、`os identity`、`os update-status` 不可用**（返回 `unknown method`），
控制面板 1.20.0.0151 上可用。遇到不可用时告诉用户「当前控制面板版本不支持」，不要重试；要查系统版本改用 `unc doctor`
（`firmware` 检查项给出固件版本）。

下面这些 CLI 做不到，直接说明并请用户去 NAS「控制面板」操作：修改或删除用户、改密码、
从群组移除成员、创建或删除群组、修改任何硬件 / 电源 / UPS 设置、检查或安装系统更新。

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. **写操作先 `--dry-run` 再确认**：`user create` 与 `group add-member` 把预览给用户看，得到明确同意后才加 `--yes`。
   `--role admin` 等于授予管理员权限，必须是用户明确要求的
3. **用户名、uid、gid 都从查询结果取**，不要猜：成员格式 `UID:用户名` 来自 `user ls`，GID 来自 `group ls`
   （`group ls --format table` 的 MEMBERS 列正好是这个格式）。`group add-member` 前必须先查到群组与用户都存在，
   见 [ctl group add-member](#ctl-group-add-member) 的核对表
4. **密码不要写进命令行**：只能用 `--password-stdin` 从标准输入传；不要把密码复述回对话、写进文件
5. 密码类字段输出恒为 `***`（用户密码、UPS 的 SNMP 凭据），**没有办法取到原值**，不要尝试
6. 执行失败后不要自动重试写操作：先 `user ls` / `group ls` 核对，避免重复创建

## ctl user ls

```bash
unc ctl user ls --format json
unc ctl user ls --role admin --format table             # 只看管理员
unc ctl user ls --keyword ali --keyword-in name --format json
unc ctl user ls --uid 1000 --name bob --format json
```

响应 `data.users[]`：

| 字段 | 类型 | 说明 |
|------|------|------|
| `uid` | int | 系统 uid（**数字**） |
| `account_type` | enum | `LOCAL` 本地 / `DOMAIN` 域用户 |
| `last_login_time`、`ctime` | str | 秒级时间戳（int64 → 字符串），`"0"` 表示没有 |
| `login_count` | int | 登录次数 |
| `user_base.username` / `nickname` / `email` / `phone` / `description` | str | 基本信息 |
| `user_base.role` | enum | `ADMIN` 管理员 / `USERS` 普通用户 |
| `user_base.groups[]` | obj | `{gid: str, name: str}` |
| `user_base.is_expired` / `expire_date` | bool / str | 是否已过期、过期日期 |
| `user_base.password` | str | 恒为 `***` 或空 |

- 不加 `--page` / `--page-size` 时**一次返回全部用户**，这是取完整列表的写法；分页从第 1 页开始，
  只给 `--page-size` 时按第 1 页处理。分页时的排列顺序与不分页时不同，不要依赖顺序
- `--keyword-in`：`any`（用户名或描述，默认）、`name`、`desc`；`--name` 区分大小写、精确匹配
- **没有按状态筛选**：设备忽略这个条件。要找过期账号，取全部后看 `user_base.is_expired`
- `expire_time` 为 `"-1"` 表示永不过期；`password` 实际总是空串（设备不返回密码）

## ctl user create

```bash
printf '%s' "$PASSWORD" | unc ctl user create alice --password-stdin --nickname Alice --dry-run
printf '%s' "$PASSWORD" | unc ctl user create alice --password-stdin --nickname Alice --yes --format json
printf '%s' "$PASSWORD" | unc ctl user create bob --password-stdin --group 1000:family --force-change-password --yes
```

- 没有 `--yes` 也没有 `--dry-run` 时直接报错，不读密码、不发请求
- `--dry-run` 同样要提供密码，预览里显示为 `***`
- `--role` 默认 `users`；`--group` 的值是 `GID:群组名`（从 `group ls` 取），可重复，不加时由服务端按角色决定默认群组
- `--force-change-password`（首次登录强制改密）与 `--deny-change-password`（禁止本人改密）不能同时用
- 成功时 `data.value` 是**新用户的 uid**（字符串，真机实测：返回 `"1018"`，`user ls` 里同一用户 uid 为 1018）
- 用户名已存在时失败：固件 1.20 上是 gRPC Unknown 加数据库唯一约束报错，错误末尾会带「用户名已存在」；
  把原文告诉用户，换名前先问

## ctl group ls

```bash
unc ctl group ls --format table
unc ctl group ls --format json
```

`data.groups[]`：`gid`（**字符串**）、`name`、`description`、`members[]`（`{uid: 字符串, name}`）。
一次返回全部群组，没有分页。

- **只列用户自建的群组**：系统内置的 `admin`（gid 10）、`users`（gid 100）、`ughomeusers`（gid 133）不在列表里——它们不能添加成员
- `groups` 为空数组表示还没有自建群组：要加成员，先请用户到「控制面板 → 用户管理 → 用户组」新建（CLI 不能建群组）

## ctl group add-member

**先查后加**：执行前必须先用 `group ls` 和 `user ls` 确认群组与用户都存在，不能凭用户的描述直接拼参数。

```bash
# 1. 查群组：找到目标群组，取 gid，并看 members[] 里有没有要加的人
unc ctl group ls --format json
# 2. 查用户：确认用户存在，取 uid 与用户名（--name 精确匹配、区分大小写）
unc ctl user ls --name bob --format json
# 3. 两边都核对通过后再预览，用户同意后才加 --yes（gid 1000、uid 1001 只是示意，以前两步的查询结果为准）
unc ctl group add-member 1000 1001:bob --dry-run
unc ctl group add-member 1000 1001:bob --yes --format json
# 4. 再查一次群组，确认 bob 已在 members[] 里
unc ctl group ls --format json
```

下面任何一项不满足就停下，把情况告诉用户，**不要调用 add-member**：

| 核对项 | 怎么判断 | 不满足时 |
|--------|----------|----------|
| 群组存在 | `group ls` 的 `data.groups[]` 里有这个 gid（或用户说的群组名）；列表为空就是没有可加的群组 | 告诉用户群组不存在，请他到「控制面板 → 用户管理 → 用户组」新建（CLI 不能建群组）；建好后重新 `group ls` 取新 gid 再加 |
| 用户存在 | `user ls --name` 查到这个用户，`uid` 与 `user_base.username` 都对得上 | 告诉用户该用户不存在；不要擅自 `user create` |
| 还不是成员 | 该群组 `members[]` 里没有这个 uid | 告诉用户已在组内，不用再加 |

- **用户要加入 `admin`、`users` 或 `ughomeusers` 时**（它们不会出现在 `group ls` 里）：说明这些系统群组不能添加成员，
  请他到「控制面板 → 用户管理 → 用户组」新建群组。CLI 对 gid 10 / 100 / 133 会在本地直接拒绝，不要换参数绕过
- 可加的群组**只以 `group ls` 为准**：`user ls` 的 `user_base.groups[]` 里还会出现 `admin`、`users`、
  `ughomeusers`（gid 133）等系统群组，它们都不能添加成员
- `group ls` 或 `user ls` 被拒（`PermissionDenied`）时**不能跳过核对直接执行**：把缺少的方法
  （`GetCreatedGroupList` / `GetUgreenUserList`）告诉用户，请他新建带这些权限节点的访问令牌
- 只追加：不移除已有成员、不改群组名与描述，已在组内的用户会被跳过
- 每个成员必须写成 `UID:用户名`，只给一半直接报错
- 成功时 `data` 为 `{}`；做完用 `group ls` 核对

## ctl hardware

```bash
unc ctl hardware fan --format json       # {"mode": "SMART_FAN_MODE"}
unc ctl hardware power --format table
unc ctl hardware ups --format json
```

| 命令 | 关键字段 |
|------|----------|
| `fan` | `mode`：`SILENT_FAN_MODE` 静音、`SMART_FAN_MODE` 自动、`FULL_SPEED_FAN_MODE` 全速、`UNKNOWN_FAN_MODE` 未知 |
| `beep` | `fan_fault`、`cache_exception`、`system_startup`、`system_shutdown`、`temperature_too_high`：true 为会鸣响 |
| `cpu` | `is_support`：`FREQUENCY_CONTROL_SUPPORTED` / `UNSUPPORTED`；`frequency`：`PERFORMANCE_MODE` / `BALANCED_MODE` / `POWER_SAVING_MODE` |
| `led` | `status`：`ON_LED_STATUS` / `OFF_LED_STATUS`；`schedule[].weekdays` 与 `bright_for_hours[]{bright, hours[]}` |
| `zram` | `enable` |
| `power` | `power_boot` 通电自启、`wake_on` 网络唤醒、`enable_scheduled_power` + `time_switches[]{frequency, time, action}`、`hard_drive_sleep` + `hard_drive_time` + `hard_drive_unit`（`M` 分 / `H` 时）、`hard_drive_strategy` 唤醒策略、`hard_drive_target_info` 选中的硬盘、`enable_hard_drive_sleep_log` 休眠日志；USB 盘同理（`usb_` 前缀） |
| `ups` | `status`、`type`（0 USB / 1 SNMP / 2 Network UPS slave）、`protect_type`（0 待机 / 1 自动关机）、等待时间（`right_now` / `standby_time` / `standby_time_unit`，见下）、`nut_server_enable`、`usb_ups_connected` / `snmp_ups_connected`、`ups_info{supplier, product_mode, battery_capacity, battery_capacity_low, estimate_supply_time}`、`ups_firmware_info.ups_firmware_version` UPS 固件版本；凭据字段恒为 `***` |

- **`cpu.is_support` 为 `FREQUENCY_CONTROL_UNSUPPORTED` 时不要报 `frequency`**：那只是零值 `PERFORMANCE_MODE`
- `power.time_switches[].action`：`DISABLE` 是关机、`ENABLE` 是开机
- **唤醒策略**：`HARD_DRIVE_WAKE_STRATEGY_ON_DEMAND` 按需唤醒（有数据读写时唤醒）、`HARD_DRIVE_WAKE_STRATEGY_LOGIN`
  登录唤醒（登录成功后唤醒存储池内的硬盘）；`UNKNOWN` 时说「当前控制面板版本没有提供」，不要猜
- **选择硬盘**：`*_target_info.pools[]` 里 `is_selected` 为 true 的存储池、`free_disks[]` 里 `is_selected` 为 true 的硬盘参与休眠；
  `support_idle` 为 false 的不能休眠（原因看 `not_support_reason`）。`pools` 与 `free_disks` 都为空就是「暂无硬盘」；
  整个 `*_target_info` 为 `null` 是控制面板没提供
- **UPS 等待时间按顺序判断**：
  1. `right_now` 为 true → 「立即执行」，不看 `standby_time`
  2. `standby_time` 为 `"-1"` → 「UPS 电量不足时」，阈值是 `ups_info.battery_capacity_low`（%）。**不是「未设置」**，也不能据此说「没有 UPS 保护」
  3. 其余 → 「自定义时间」：`standby_time` + `standby_time_unit`（0 秒 / 1 分 / 2 时），如 `"30"` + `1` 是 30 分钟

  「立即执行」时 `standby_time` 也是 `"-1"`，只看 `standby_time` 会误判成「电量不足」，必须先看 `right_now`。
  `ups_info.enter_standby_time` 是待机前的秒数（自定义 30 分钟时为 1800），只作佐证，以上面三步为准
- **UPS 固件版本看 `ups_firmware_info.ups_firmware_version`**（如 `V3.7`），不要拿 `unc doctor` 的固件（那是 NAS 系统版本）
  或 `snmp_ver`（SNMP 协议版本）代替；版本为空串（没连 UPS）或 `ups_firmware_info` 为 `null`（控制面板版本旧）时说读不到
- `ups_info.estimate_supply_time` 为 `-1` 表示市电供电，不是「剩余 -1 分钟」

## ctl os

```bash
unc ctl os identity --format json        # {"system_version": "1.19.1.0079", "model": "DXP4800"}
unc ctl os update-status --format json   # {"version": "1.19.2.0010", "status": "OS_UPDATE_STATUS_HAS_UPDATE"}
```

- 版本号是四段，比较大小要逐段按整数比，不能按字符串比
- `update-status` 的 `version` 为空表示没有新版本；`status`：`HAS_UPDATE` 有更新、`DOWNLOADING` 下载中、
  `INSTALLABLE` 可安装、`INSTALLING` 安装中、`REBOOT` 待重启、`UNSPECIFIED` 未知（不是「已是最新」）
- 它只读当前状态，不会触发检查或下载；用户要更新系统时请他们在「控制面板 → 系统更新」操作

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `危险操作需要 --yes 确认` | 写操作未确认 | 先 `--dry-run` 给用户看，同意后再加 `--yes` |
| `需要密码` / `标准输入里没有密码` | `user create` 没拿到密码 | 用 `--password-stdin` 传入 |
| `格式不对，应为 ID:名称` | 成员或群组只给了一半 | 从 `user ls` / `group ls` 取完整的 `ID:名称` |
| `目标不存在` | 群组或用户不存在 | 重新查询确认 ID |
| `group add-member` 报「gid 10 / 100 / 133 是系统内置的 … 群组，不能添加成员」 | 本地拒绝，没有发请求 | 请用户到「控制面板 → 用户管理 → 用户组」新建群组，再从 `group ls` 取新 gid |
| `group add-member` 返回 HTTP 500 `record not found`（带「该 gid 不是自建群组」提示） | 该 gid 不存在，或是其他系统群组 | 不要重试；回到 `group ls` / `user ls` 按核对表重新确认 |
| 「该方法在当前 NAS 上不可用」 | 设备上的控制面板没有该方法 | 停止重试，跑 `unc doctor` 后告知用户 |
