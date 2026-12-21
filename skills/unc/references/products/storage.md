# storage 产品参考（protobuf 通道）

NAS 存储管理命令组，走 protobuf 开放 CLI 通道
（`POST /ugreen/opencli/v1/ugreen.storage.grpc/storage.Storage/{method}`），
请求与响应都是 pb 编码。

socket 与 `file`、`docker`、`download` 都不同（`ugreen.storage.grpc`），
访问令牌需要单独授予这些方法的权限节点。

`unc storage` 使用 `~/.unc/auth.json` 中的登录态。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`storage disk ls`](#storage-disk-ls) | `DiskList` | 全部内置磁盘：槽位、型号、容量、健康状态、温度 |
| [`storage pool ls`](#storage-pool-ls) | `PoolList` | 全部存储池：状态、描述、组成磁盘与池下的卷 |
| [`storage volume ls`](#storage-volume-ls) | `VolumeList` | 全部可见存储卷：容量、文件系统、挂载点、警告、描述 |
| [`storage disk smart`](#storage-disk-smart) | `AllDiskSmartInfo` | 全部磁盘的原始 SMART 信息（**敏感，需确认**） |

**全部是只读查询，每个命令一次返回全部结果，没有分页、没有按名称筛选。**
下面这些用户请求，CLI 一律做不到，直接说明并请他们去 NAS 的「存储管理」界面操作：

- 创建、扩容、删除、修复存储池或存储卷
- 更换磁盘、设置热备、配置 SSD 缓存
- 磁盘休眠设置、SMART 检测（发起自检）
- 外接存储（USB / 扩展柜）的信息
- 已损毁的存储卷（`volume ls` 不返回它们）

## Agent 规范

1. 始终加 `--format json`
2. **选对命令**：问「硬盘健康吗 / 温度多少」用 `disk ls`；问「空间还剩多少」用 `volume ls`；
   问「RAID 级别 / 存储池状态 / 哪块盘在哪个池 / 有没有缺盘」用 `pool ls`。这三条就能回答绝大多数问题
3. **`disk smart` 只在用户明确要 SMART 原始数据或诊断导出时才用**，并且先告诉用户
   「结果含磁盘型号、序列号与完整健康详情」，得到同意后再加 `--yes` 执行。
   不要为了「顺便看看」去调它，也不要把它的完整输出贴回对话
4. **序列号默认是遮蔽的**（`***`）。只有用户明确要序列号（保修、报修、核对实物）时才加
   `--show-serial`；拿到后只回答用户问的那一块盘，不要整表复述
5. `--dry-run` 使用本地预览，服务端请求不支持预演。

## 输出结构

一元调用且非扇出，信封是 `data` 而不是 `items[]`：

```json
{
  "success": true,
  "action": "/storage.Storage/VolumeList",
  "data": { "volumes": [ { "info": { "name": "volume1", "total": "1099511627776" }, "mnt_path": "/volume1" } ] }
}
```

### 编码陷阱

1. **容量是 uint64，渲染成 JSON 字符串**：`"size": "4000787030016"`，单位字节。比较或计算前先转数字
2. **`total` 为 `"0"` 表示未挂载或读不到容量，此时不要计算使用率**，也不要说「这个卷是空的」
3. **`temperature` 为 `0` 表示设备不支持或读不到，不是 0 摄氏度**。向用户说「读不到温度」
4. **磁盘名两种写法**：`disk ls` 里是 `sda`，`pool ls` 的 `disks[].name` 里是 `/dev/sda`。
   关联两边数据时去掉 `/dev/` 再比
5. **枚举前缀不统一**：磁盘健康状态是裸的 `GOOD` / `FAULT`，其余都带前缀
   （`DISK_STATUS_`、`POOL_LEVEL_`、`POOL_STATUS_`、`VOLUME_STATUS_`、`VOLUME_WARN_FLAG_`、`PURPOSE_`）
6. **枚举值偶尔会是数字**：NAS 比 CLI 新时，CLI 不认识的取值会渲染成数字（如 `"status": 9`）。
   照实告诉用户「状态未知（9）」，不要猜它对应哪个含义

## storage disk ls

```bash
unc storage disk ls --format json
unc storage disk ls --format table
unc storage disk ls --lang zh-CN --format json     # label / used_for 用中文
unc storage disk ls --show-serial --format json    # 仅在用户明确要序列号时
```

响应 `data.list[]` 字段：

| 字段 | JSON 类型 | 说明 |
|------|-----------|------|
| `name` | str | 块设备名，不含 `/dev/`，如 `sda`、`nvme0n1` |
| `slot` | str | 槽位，如 `ata1` / `nvme0`；无法确定时为空 |
| `block_type` | str | `INTERNAL_HDD` / `INTERNAL_SSD` / `INTERNAL_NVME` / `UNKNOWN` |
| `model` / `brand` | str | 型号 / 厂商；设备未提供时为空 |
| `serial` | str | **默认 `***`**；设备未提供时为空 |
| `size` | str | uint64，字节；读不到时为 `"0"` |
| `label` | str | 展示名称，语言由 `--lang` 决定 |
| `status` | str | 见下表 |
| `temperature` | num | 摄氏度；**`0` = 读不到** |
| `is_standby` | bool | 是否正在休眠 |
| `used_for` | str | 用途说明，如「用于存储池1」「SSD缓存」；未使用时为空 |

| `status` | 含义 | 怎么对用户说 |
|----------|------|--------------|
| `GOOD` | 良好 | 正常 |
| `WARNING` | SMART 出现非致命错误 | 建议关注并备份 |
| `DANGER` | SMART 返回致命错误 | **建议尽快备份并更换** |
| `FAULT` | 读取 SMART 失败，无法与硬盘正常通信 | 硬盘可能故障或接触不良 |
| `UNSUPPORTED` | 不支持 / 无法检测 | 无法判断健康状态，**不要说成「正常」** |

`--lang` 接受 BCP 47 语言标签（`zh-CN`、`en-US`）。不写时跟随 CLI 语言；服务端不支持的值
通常回落到英文，个别固件会报 `InvalidArgument`，此时去掉 `--lang` 重试一次即可。

## storage pool ls

```bash
unc storage pool ls --format json
unc storage pool ls --format table
```

响应 `data.pool_list[]` 字段：

| 字段 | JSON 类型 | 说明 |
|------|-----------|------|
| `name` | str | 池名，如 `pool1` |
| `level` | str | `POOL_LEVEL_` + `BASIC` / `JBOD` / `RAID0` / `RAID1` / `RAID5` / `RAID6` / `RAID10` / `UNKNOWN` |
| `label` | str | 展示名称 |
| `status` | str | 存储池状态，见下文 |
| `description` | str | 用户在「存储管理」里填的描述；没填时为空串 |
| `disks[]` | arr | 组成该池的磁盘：`name`（`/dev/sda`）、`label`、`size`(str)、`status`、`disk_type` |
| `volumes[]` | arr | 池下的非损毁卷，字段同 `volume ls` 的 `info`。**其中的 `pool_name` 是底层卷组名（如 `ug_0CE691_…_pool6`），不是 `pool1`**——池名用外层的 `name` |

`status` 是 `POOL_STATUS_` + `GOOD` / `DISK_WARNING` / `DEGRADED` / `BROKEN` / `SYNCING` / `REBUILDING` 等。
`DEGRADED`（冗余已失去）与 `BROKEN`（数据可能不可访问）要明确提醒用户尽快处理；同步、重建、
扩容一类的进行中状态，提醒完成前不要拔盘。**`GOOD` 是零值，服务端没填时也显示成它**，
所以仍要看 `disks[].status`。

`disks[].status`：`DISK_STATUS_GOOD` / `DISK_STATUS_UNHEALTHY` / `DISK_STATUS_WARNING` /
`DISK_STATUS_MISSING`。**缺盘不会让命令失败**——`success` 仍是 `true`，要自己检查每块盘的
`status`。`DISK_STATUS_MISSING` 的盘 `name` 可能为空。看到缺盘或不健康的盘，明确提醒用户
该池已降级或有风险。

## storage volume ls

```bash
unc storage volume ls --format json
unc storage volume ls --format table
```

响应 `data.volumes[]` 字段：

| 字段 | JSON 类型 | 说明 |
|------|-----------|------|
| `info.name` | str | 卷名，如 `volume1` |
| `info.label` | str | 展示名称 |
| `info.total` / `info.used` | str | uint64，字节；**未挂载时为 `"0"`** |
| `info.pool_name` | str | 所属存储池 |
| `info.status` | str | `VOLUME_STATUS_OK` / `WARNING` / `READ_ONLY` / `DEGRADED` |
| `info.has_cache` / `info.cache_name` | bool / str | SSD 缓存；`has_cache=false` 时忽略 `cache_name` |
| `file_system` | str | `btrfs` / `ext4` / `xfs`；未格式化时为空 |
| `mnt_path` | str | 挂载点，如 `/volume1`；未挂载时为空 |
| `ready_to_use` | bool | 当前能否正常读写。**看条目级的这个，不要看 `info.ready_to_use`**（后者在这个命令里恒为 `false`） |
| `device` / `lv_uuid` / `fs_uuid` | str | 块设备路径与 UUID |
| `warn_flags[]` | arr | 见下表；没有警告时为空数组 |
| `purpose` | str | `PURPOSE_NORMAL`（数据空间）/ `PURPOSE_SURVEILLANCE`（监控空间）/ `PURPOSE_HIGH_SPEED`（性能空间） |
| `description` | str | 用户在「存储管理」里填的存储空间描述；没填时为空串。注意它在条目级，`info` 里没有 |

| `warn_flags` | 含义 |
|--------------|------|
| `VOLUME_WARN_FLAG_NOT_MOUNT` | 未挂载 |
| `VOLUME_WARN_FLAG_SPACE_ALERT` | 空间不足 |
| `VOLUME_WARN_FLAG_FS_ERROR` | 文件系统错误，可尝试修复 |
| `VOLUME_WARN_FLAG_FS_DESTROY` | 文件系统损毁，无法修复 |
| `VOLUME_WARN_FLAG_READ_ONLY` | 文件系统变为只读 |
| `VOLUME_WARN_FLAG_UNSPECIFIED` | 等同于没有警告 |

条目级的 `ready_to_use` 为 `false` 时，结合 `info.status` 与 `warn_flags` 向用户说明原因。
**`info.status` 是 `VOLUME_STATUS_OK` 不代表没问题**：空间不足的卷状态仍是 OK，只在
`warn_flags` 里多一项 `VOLUME_WARN_FLAG_SPACE_ALERT`，两个字段要一起看。
`mnt_path` 就是 `unc file` 里用的路径前缀，可以接着用 `unc file du` 查目录占用。

## storage disk smart

```bash
unc storage disk smart --yes --format json
unc storage disk smart --yes --format table              # 每块盘一行健康摘要
unc storage disk smart --yes --output smart.json         # 诊断导出
```

**没有 `--yes` 会直接报错，不发请求。** 这是敏感诊断数据：先向用户说明并取得同意。

响应 `data` 是以磁盘名为键的对象（`sda`，不含 `/dev/`，与 `disk ls` 的 `name` 对得上）：

```json
{
  "success": true,
  "action": "/storage.Storage/AllDiskSmartInfo",
  "data": {
    "sda": {
      "disk_info": {
        "name": "sda", "model": "ST2000DM005-2CW102", "serial": "***",
        "size": 2000398934016, "status": 1, "temperature": 41, "power_on_hours": 23432
      },
      "smart_info": {
        "is_testing": false,
        "last": { "status": 1, "last_time": 0, "next_time": 1790848800 },
        "report": [
          { "id": 1, "name": "Raw_Read_Error_Rate", "value": 80, "worst": 64, "thresh": 6,
            "raw": 103166538, "raw_string": "103166538", "status": 1 }
        ]
      },
      "ihm_info": { "is_testing": false, "report_code": 4 }
    }
  }
}
```

- `disk_info`：磁盘概况。`status` 是数字（`1` 对应 `disk ls` 的 `GOOD`）；
  **判断健康状态以 `disk ls` 的 `status` 为准**，那边是有名字的枚举。
  **这里的 `size` 是 JSON 数字**，`disk ls` 里是字符串
- `smart_info.report[]`：SMART 属性表，每项有 `id`、`name`、`value`、`worst`、`thresh`、`raw`、`status`。
  `value` 低于或等于 `thresh` 才是该属性告警；不要拿 `raw` 的大小直接下结论
  （希捷盘的 `Raw_Read_Error_Rate` 原始值本来就很大）
- `smart_info.last` / `ihm_info.last`：上次自检的状态与时间（unix 秒，`0` 表示没有）
- **键下面的内容随固件可能不同**：较新的固件可能直接给该盘 `smartctl --json` 的输出
  （`model_name`、`smart_status.passed`、`temperature.current`、`power_on_time.hours`）。
  取字段前先判断 `disk_info` 是否存在，不存在就按 smartctl 的字段读
- 没有磁盘时 `data` 是 `{}`
- 序列号、WWN 等唯一标识默认是 `***`；`--show-serial` 才显示原值
- 输出可能很大（每块盘几十个属性）。只要结论时用 `--format table`

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| 「该 NAS 未启用开放 CLI 通道」（HTTP 404） | 网关没开 | 停止重试，提示用户检查固件 |
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `Unimplemented` | 固件的存储服务没有该方法 | 停止重试，运行 `unc doctor` 查看版本 |
| `InvalidArgument`（`disk ls`） | `--lang` 的值服务端不支持 | 去掉 `--lang` 重试一次 |
| `Unavailable` / `Internal` | 存储服务暂时无法枚举 | 稍后重试一次；仍失败则告知用户 |
| 「需要 --yes 确认」 | `disk smart` 未确认 | 先向用户说明并取得同意，不要自行加 `--yes` |

四个方法的权限是分开的：`disk ls` 能用不代表 `disk smart` 有权限。

## 常用流程

**「我的 NAS 硬盘还好吗？」**

```bash
unc storage disk ls --format json       # 逐块看 status 与 temperature
unc storage pool ls --format json       # 看池 status，以及有没有 DISK_STATUS_MISSING / UNHEALTHY
```

两条都正常才能说「硬盘状态正常」。`UNSUPPORTED` 与温度 `0` 要如实说成「读不到」。

**「还剩多少空间？」**

```bash
unc storage volume ls --format json
```

可用空间 = `info.total` − `info.used`（先转成数字）。`total` 为 `"0"` 的卷跳过并说明它未挂载。
