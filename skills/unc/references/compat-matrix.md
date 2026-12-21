# unc 内置兼容表

> 本表随 unc 内置，与当前 CLI 版本判定失败原因时用的是同一份数据。

这张表记录的是**已验证的事实**：某个方法在某个组件版本上不可用，或自某版本起才提供。
表里没有的方法不代表可用，只代表没人验证过它的版本要求——unc 因此不会对它断言任何版本。

## 组件

| 组件 | 名称 | app_id | 升级渠道 | CLI 核心依赖 |
| --- | --- | --- | --- | --- |
| `app:com.ugreen.appmgr` | 应用中心 | com.ugreen.appmgr | 随固件更新 | 是 |
| `app:com.ugreen.ctlmgr` | 控制面板 | com.ugreen.ctlmgr | 随固件更新 | 是 |
| `app:com.ugreen.docker` | Docker | com.ugreen.docker | 应用中心单独更新 | 否 |
| `app:com.ugreen.downloadmgr` | 下载中心 | com.ugreen.downloadmgr | 应用中心单独更新 | 否 |
| `app:com.ugreen.filemgr` | 文件管理 | com.ugreen.filemgr | 随固件更新 | 是 |
| `app:com.ugreen.globalsearch` | 全局搜索 | com.ugreen.globalsearch | 随固件更新 | 否 |
| `app:com.ugreen.storagemgr` | 存储管理 | com.ugreen.storagemgr | 随固件更新 | 否 |
| `app:com.ugreen.taskmgr` | 任务管理器 | com.ugreen.taskmgr | 随固件更新 | 否 |
| `firmware` | 系统固件（UGOS） | — | 系统更新 | 是 |

## 服务归属

方法失败时，先按 (socket, service) 定位组件；表里没有的组合无法归属，只能给线索。

| socket | service | 组件 |
| --- | --- | --- |
| `ugreen.app.grpc` | `app.App` | `app:com.ugreen.appmgr` |
| `ugreen.ctlserv.internal.grpc` | `ctlserv.Hardware` | `app:com.ugreen.ctlmgr` |
| `ugreen.ctlserv.internal.grpc` | `ctlserv.Internal` | `app:com.ugreen.ctlmgr` |
| `ugreen.ctlserv.internal.grpc` | `ctlserv.Network` | `app:com.ugreen.ctlmgr` |
| `ugreen.dockerserv.internal.grpc` | `docker.Docker` | `app:com.ugreen.docker` |
| `ugreen.downloadserv.internal.grpc` | `download.DownloadService` | `app:com.ugreen.downloadmgr` |
| `ugreen.filemgr.internal.grpc` | `filemgr.Filemgr` | `app:com.ugreen.filemgr` |
| `ugreen.filemgr.internal.grpc` | `ugidl.filesystem.Filesystem` | `app:com.ugreen.filemgr` |
| `ugreen.search.grpc` | `search.Search` | `app:com.ugreen.globalsearch` |
| `ugreen.storage.grpc` | `storage.Storage` | `app:com.ugreen.storagemgr` |
| `ugreen.taskmgr.internal.grpc` | `taskserv.TaskManage` | `app:com.ugreen.taskmgr` |

## 已知不可用

**修复版本为「未确认」时，unc 只会说明该版本不可用，不会给出升级目标版本。**

| 方法 | 组件 | 不可用版本 | 原因 | 修复版本 | 说明 |
| --- | --- | --- | --- | --- | --- |
| `GetAppStatus` | `app:com.ugreen.appmgr` | 1.19.0.0143 | `unknown_method` | 1.20.0.0083 | 应用中心 1.19.0.0143 返回 unknown method GetAppStatus（套件 proto 尚无该方法）；应用中心 1.20.0.0083 上已实测可用 |
| `Search` | `app:com.ugreen.appmgr` | 1.19.0.0143 | `unknown_method` | 1.20.0.0083 | 应用中心 1.19.0.0143 返回 unknown method Search（套件 proto 尚无该方法）；应用中心 1.20.0.0083 上已实测可用 |
| `Start` | `app:com.ugreen.appmgr` | 1.19.0.0143 | `unknown_method` | 1.20.0.0083 | 应用中心 1.19.0.0143 返回 unknown method Start（套件 proto 尚无该方法）；应用中心 1.20.0.0083 上已实测可用 |
| `Stop` | `app:com.ugreen.appmgr` | 1.19.0.0143 | `unknown_method` | 1.20.0.0083 | 应用中心 1.19.0.0143 返回 unknown method Stop（套件 proto 尚无该方法）；应用中心 1.20.0.0083 上已实测可用 |
| `GetZramConfig` | `app:com.ugreen.ctlmgr` | 1.19.0.0163 | `unknown_method` | 1.20.0.0151 | 控制面板 1.19.0.0163 返回 unknown method GetZramConfig（套件 proto 尚无该方法）；控制面板 1.20.0.0151 上已实测可用 |
| `GetOsIdentity` | `app:com.ugreen.ctlmgr` | 1.19.0.0163 | `unknown_method` | 1.20.0.0151 | 控制面板 1.19.0.0163 返回 unknown method GetOsIdentity（套件 proto 尚无该方法）；控制面板 1.20.0.0151 上已实测可用 |
| `GetOsUpdateStatus` | `app:com.ugreen.ctlmgr` | 1.19.0.0163 | `unknown_method` | 1.20.0.0151 | 控制面板 1.19.0.0163 返回 unknown method GetOsUpdateStatus（套件 proto 尚无该方法）；控制面板 1.20.0.0151 上已实测可用 |
| `GetGeneralConfig` | `app:com.ugreen.ctlmgr` | 1.20.0.0151 | `version_too_low` | 1.20.0.0153 | 控制面板 1.20.0.0151 的开放 CLI 权限快照未声明 ctlserv.Network，网关回 424 method_not_provided；控制面板 1.20.0.0153 上已实测可用 |
| `GetIfaceList` | `app:com.ugreen.ctlmgr` | 1.20.0.0151 | `version_too_low` | 1.20.0.0153 | 控制面板 1.20.0.0151 的开放 CLI 权限快照未声明 ctlserv.Network，网关回 424 method_not_provided；控制面板 1.20.0.0153 上已实测可用 |
| `GetComposeProjectLogs` | `app:com.ugreen.docker` | 1.19.0.0075 | `unknown_method` | 未确认 | Docker 1.19.0.0075 返回 unknown method GetComposeProjectLogs（套件 proto 尚无该方法），尚无已确认的修复版本 |
| `PullImage` | `app:com.ugreen.docker` | 1.19.0.0075 | `unknown_method` | 未确认 | Docker 1.19.0.0075 返回 unknown method PullImage（套件 proto 尚无该方法），尚无已确认的修复版本 |
| `RestartContainer` | `app:com.ugreen.docker` | 1.19.0.0075 | `unknown_method` | 未确认 | Docker 1.19.0.0075 返回 unknown method RestartContainer（套件 proto 尚无该方法），尚无已确认的修复版本 |
| `StartContainer` | `app:com.ugreen.docker` | 1.19.0.0075 | `unknown_method` | 未确认 | Docker 1.19.0.0075 返回 unknown method StartContainer（套件 proto 尚无该方法），尚无已确认的修复版本 |
| `StopContainer` | `app:com.ugreen.docker` | 1.19.0.0075 | `unknown_method` | 未确认 | Docker 1.19.0.0075 返回 unknown method StopContainer（套件 proto 尚无该方法），尚无已确认的修复版本 |
| `DownloadFile` | `app:com.ugreen.appmgr` | 1.19.0.0143 | `not_compiled_for_stream` | 1.20.0.0083 | 应用中心 1.19.0.0143 握手即 400 unsupported_stream（该方法未编译进 app_serv）；应用中心 1.20.0.0083 上已实测可用 |
| `Du` | `app:com.ugreen.filemgr` | 1.17.20.0033 | `not_implemented` | 1.17.20.0045 | 文件管理 1.17.20.0033 上 Du 是服务端桩；1.17.20.0045 实测已恢复（2026-08-27 也曾可用，说明可用性不随版本单调递增） |
| `GetCpuMetric` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetCpuMetric（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetDiskMetric` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetDiskMetric（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetGpuMetric` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetGpuMetric（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetMemMetric` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetMemMetric（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetNetTraffic` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetNetTraffic（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetProcessResource` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetProcessResource（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetRunOverview` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetRunOverview（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetServiceResource` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetServiceResource（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |
| `GetVolumeMetric` | `app:com.ugreen.taskmgr` | 1.18.0.0033 | `unknown_method` | 1.20.0.0085 | 任务管理器 1.18.0.0033 返回 unknown method GetVolumeMetric（套件 proto 尚无该方法）；任务管理器 1.20.0.0085 上已实测可用 |

## 最低版本要求

（无）

## 给 Agent 的用法

- 不要用本表替代命令的实际返回。命令失败时，`error_detail` 与 `compatibility_hint` 已经
  带上了本表得出的结论，直接读那两个字段即可。
- `error_detail` 出现即可信：按 `recommended_action` 与 `requirements[]` 告知用户，停止重试。
- `compatibility_hint` 只是线索：先跑 `unc doctor --format json` 拿到组件版本，再告诉用户，
  **不要自行推断目标版本**。
- 字段含义与处理方式见 `SKILL.md` 中「调用失败时先读响应里的结构化字段」一段，
  以及 `references/products/file.md` 的「固件差异」一节。
