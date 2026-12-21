# taskmgr 产品参考（protobuf 通道）

NAS 任务管理器命令组：CPU、GPU、内存、网络、硬盘、存储空间的实时指标，以及各服务、各进程的资源占用。
走 protobuf 开放 CLI 通道（`/ugreen/opencli/v1/ugreen.taskmgr.internal.grpc/taskserv.TaskManage/{method}`），
请求与响应都是 pb 编码。

socket 是 `ugreen.taskmgr.internal.grpc`，与其他产品都不同，访问令牌需要单独授予这些方法的权限节点。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`taskmgr overview`](#taskmgr-overview) | `GetRunOverview` | 一次取回总览：CPU、GPU、内存、风扇、各网口、各硬盘、存储空间读写 |
| `taskmgr cpu` | `GetCpuMetric` | CPU 使用率与温度 |
| `taskmgr gpu` | `GetGpuMetric` | 每块 GPU 的使用率 |
| `taskmgr mem` | `GetMemMetric` | 内存使用率、可用、总量 |
| `taskmgr net` | `GetNetTraffic` | 合计与各网口收发速率 |
| `taskmgr disk [--interval N]` | `GetDiskMetric` | 合计与各硬盘读写速率 |
| `taskmgr volume [--interval N]` | `GetVolumeMetric` | 合计与各存储空间读写速率 |
| [`taskmgr service ls`](#taskmgr-service-ls--process-ls) | `GetServiceResource` | 各服务的 CPU、内存、磁盘读写 |
| [`taskmgr process ls`](#taskmgr-service-ls--process-ls) | `GetProcessResource` | 各进程的 PID、状态、CPU、内存、磁盘读写 |

**旧版任务管理器（1.18.0.0033）上这 9 个方法都不可用**（返回 `unknown method`；2026-10-10 实测），
任务管理器 1.20.0.0085 上全部可用（2026-10-11 实测）。遇到「该方法在当前 NAS 上不可用」时停止重试，告诉用户当前任务管理器版本不支持，
请他们在 NAS 的「任务管理器」界面查看；`unc doctor` 的 `methods` 检查项会列出这些方法。
磁盘健康与温度可以改用 `unc storage disk ls`。

**全部是只读查询，返回调用那一刻的瞬时值。** 不能结束进程、停止或重启服务，没有历史曲线。
要看趋势就隔几秒再调一次，把两次结果都告诉用户，不要只凭一次采样下结论。

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. 问「NAS 卡不卡 / 负载高不高」先用 `overview`，一条命令就够；具体到哪个程序占资源再用 `process ls` / `service ls`
3. 找占用最高的：`process ls --sort cpu --top 10`（或 `--sort mem`）；排序与截取在本地做，不加 `--sort` 时保持服务端顺序
4. **看清单位再报数**（见下表），尤其不要把硬盘的 KB/s 当成 B/s
5. 硬盘健康、温度、容量用 `unc storage disk ls`；这里的硬盘数据只适合看读写负载

## 单位

| 字段 | 单位 |
|------|------|
| `*_percent` | 百分比（数字） |
| `cpu_temperature`、`disks[].temperature` | 摄氏度；**0 表示读不到** |
| `mem_used`、`mem_total`、`available`、`total`、`size`、`consume.mem_used` | 字节（**字符串**） |
| 网络 `send_rate` / `recv_rate` | **字节/秒**（字符串） |
| 硬盘、存储空间 `read_rate` / `write_rate`、`volume_read_rate` / `volume_write_rate` | **千字节/秒**（字符串） |
| 服务 / 进程 `consume.disk_read_speed` / `disk_write_speed` | **字节/秒**（字符串） |
| `device_fans[].speed` | 转/分 |

## taskmgr overview

```bash
unc taskmgr overview --format json
unc taskmgr overview --format table
```

`data`：`cpu_used_percent`、`cpu_temperature`、`gpu_used_percent`、`mem_used_percent`、`mem_used`、`mem_total`、
`device_fans[]{speed}`、`nets[]{name, send_rate, recv_rate}`、
`disks[]{name, status, disk_type, size, temperature, used_percent, read_rate, write_rate}`、
`volume_read_rate`、`volume_write_rate`。

- `disks[].status` 与 `storage disk ls` 同一套枚举：`GOOD` 正常、`FAULT` 故障等
- `overview` 的 `nets[]` / `disks[]` 不含合计项；`net` / `disk` / `volume` 命令里 `name` 为 `overview` 的那一条是合计

## taskmgr service ls / process ls

```bash
unc taskmgr process ls --sort cpu --top 10 --format json
unc taskmgr process ls --sort mem --top 10 --format table
unc taskmgr service ls --sort cpu --format json
```

- `--sort`：`cpu` / `mem` 从高到低，`name` 升序；`process ls` 还有 `pid`
- `--top N` 在排序后截取前 N 条；0 表示全部
- `data.services[]`：`{name, consume}`；`data.processes[]`：`{name, pid, status, consume}`
- `consume`：`{cpu_used_percent, mem_used, mem_used_percent, disk_read_speed, disk_write_speed}`
- 进程 `status`：`PROCESS_STATUS_RUNNING` 运行、`SLEEP` 可中断等待、`IDLE` 长时间睡眠、`BLOCKED` 不可中断等待（多为 I/O）、
  `LOCK` 等锁、`STOP` 已停止、`WAIT` 空闲中断线程、`ZOMBIE` 已退出未回收、`UNSPECIFIED` 未知

用户要结束进程或停止服务时：说明 CLI 做不到，请他们在 NAS「任务管理器」里操作。

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| `--sort 取值 … 无效` / `--top 不能为负数` / `--interval 不能为负数` | 参数错误 | 按报错里列出的取值改 |
| 「该方法在当前 NAS 上不可用」 | 设备上的任务管理器没有该方法 | 停止重试，跑 `unc doctor` 后告知用户 |
