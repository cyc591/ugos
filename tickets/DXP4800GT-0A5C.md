# DXP4800GT-0A5C · 异常关机（kernel panic）工单

- 标签：`[DXP4800GT-0A5C|X48006J65B000A5C]`
- 机型：DXP4800GT-0A5C（x86_64，AMD Raven APU 集显 Vega/VRAM 512M，VCN v1），固件 **1.20.0.0142**（2026-10-24 17:28 从 1.19.1.0126 升级）
- SN：X48006J65B000A5C；微信昵称：Strawberry
- 存储：pool1 = md1 raid1 单成员 sda2 约 3.6T [U]（UGOS 单盘池形态，非掉盘）；sdb = 外接 exFAT（10-25 16:57 用户主动 eject）
- 现象：设备异常关机自动重启，10-24、10-25 各一次

## 时间线（诊断包 diag_X48006J65B000A5C_2610251826.tgz，采于 10-25 18:26）
| 时间 | 事件 |
|---|---|
| 10-24 16:21 / 16:35 | 两次启动（间隔 14 分钟） |
| 10-24 17:22 | 正常启动（ug_reset_reason：normal_poweroff 17:21 → boot） |
| 10-24 17:28:19-35 | **固件升级 0126 → 0142**（ugreen-upgrade.txt，内核 6.18.15 #f586cf5b8315） |
| 10-24 17:30:15 | 正常重启激活新固件（normal_reboot，sw_hw_match） |
| **10-24 18:02:44** | **FAULT — Kernel Panic**（升级后仅 32 分钟）：[1907.575] rcu_preempt stall（CPU1 掉队）→ [1911.926-934] CPU4/5/6 软锁各 22s（docservice/xunlei_serv/kworker）→ [1919.683] watchdog hard LOCKUP on CPU1 → panic。CPU1 卡在 `amdgpu_ih_process → amdgpu_irq_handler`，RIP `vega10_ih_get_wptr+0x5d`，受害任务 thumb_worker_fo |
| 10-24 18:02:53 | panic 后重启（ramoops 落 pstore/20261024_180215） |
| **10-25 10:30:45** | **FAULT — Kernel Panic**（同内核运行 16.5 小时后）：无前奏，[59253.069] 直接 hard LOCKUP on CPU1。卡在 `amdgpu_irq_dispatch → amdgpu_ih_process → amdgpu_irq_handler`，RIP `amdgpu_ih_decode_iv_helper+0x21`，受害任务 kswapd0 |
| 10-25 10:30:54 | 重启后至今稳定（ramoops 落 pstore/20261025_103016） |

## 根因
CPU1 在 amdgpu 中断处理（IH 环）中死循环 → NMI watchdog 判定 hard LOCKUP → kernel panic 自动复位。Raven APU 集显（Vega10 IH）中断环 stall，10-24 伴 RCU stall + 3 CPU 软锁级联（系统冻结约 12-22 秒后 panic）。两次 panic 均发生在升级 0142 新内核之后。

## 结论
- 异常关机 = **内核 panic（软件故障）**，非掉电（ug_reset_reason 明确 kernel_panic/sw_only，0xCF9 写入 = panic 后软件复位）、非盘体（md 无事件、无 I/O 错误）、非内存（EDAC 在线但零纠错记录）、非温度（无热关机记录）。
- `psp gfx command LOAD_TA(0x1) failed (0x7)` 为 Raven 平台固有噪声，历次启动均有，无关。
- 触发面待研发定位：GPU 负载场景（10-24 受害任务 thumb_worker_fo=缩略图 worker）可能诱发 IH stall；10-25 无 GPU 负载受害者为 kswapd，提示也可能自发。

## 待办
- ~~TAPD 提单~~ 已生成（2026-10-25，标题：【国内客户 0142 稳定性】DXP4800GT升级0142后反复kernel panic，CPU卡死amdgpu中断处理（IH环）触发hard lockup）
- 复现方向：缩略图/AI 相册等 GPU 负载 + 长时间运行观察；如再现有条件保留现场（勿重启，先抓 dmesg）
- 客户话术：待小陈确认后出（口径=软件缺陷导致自动重启、非硬件损坏、数据不受影响、已提单研发跟进）
