# root@hu · 保险箱文件移出失败工单

- 标签：`[root@hu|RK3588]`
- 机型：DH4300PLUS（RK3588C，单池双盘 3.6T，sda/sdb RAID1，md1 [UU]），固件 **1.20.0.0142**
- SN：H43001J50F009EBB；微信昵称：迪
- 现象：保险箱内视频移出到共享文件夹失败，客户端报"获取文件信息失败"（截图：保险箱"冰淇淋"目录 6 个文件移出失败）

## 排查时间线（2026-10-25）
| 步骤 | 命令/证据 | 发现 |
|---|---|---|
| 1 | 客户内核日志（dmesg） | `RGA_MMU unsupported memory larger than 4G` 刷屏 → 排除：RK3588 RGA 2D 引擎 MMU 仅 32 位地址空间，>4G buffer 映射失败，影响缩略图/封面/转码，与文件移出无因果（伴发噪声） |
| 2 | vault_serv 日志 | `ugvault/internal/fs/file.go:211 doRead <id>: corrupt block #N: cipher: message authentication failed` = 加密层 AEAD 完整性校验失败 = 底层密文块损坏，与客户端"获取文件信息失败"对应 |
| 3 | `grep -ac "corrupt block" vault_serv.slog` | **998 条** |
| 4 | `grep -aoE "doRead [0-9]+" \| sort -u` | **58 个不同文件句柄**：24117297~24117693 连续段 + 24249521（成片=同一批写入会话） |
| 5 | `cat /proc/mdstat` | md1 active raid1 sdb2[0] sda2[1] **[UU]**，阵列健康 |
| 6 | sda/sdb SMART | Reallocated=0 / Pending=0 / Offline_Uncorrectable=0 / UDMA_CRC=0，**全绿** |
| 7 | `grep syslog /var/ugreen/log/syslog` | No such file → 断电史换路径查（log/ 子目录、pstore、last） |
| 8 | `last -x reboot` | **两个异常重启簇**：10-17 19:02/19:13/19:52（50 分钟内 3 次，uptime 9min/38min）；10-23 22:51/23:11/23:22（31 分钟内 2 次短 uptime）。**全程无 shutdown system down 记录** = 每次都是非正常结束（崩溃/掉电），正常关机会有 shutdown 条目。10-23 两条 duration 异常（1+00:10/1+00:30 vs 表面时间差）= 掉电后 RTC 重置/NTP 追表的时钟跳变迹象。live 机无 /var/ugreen/log/log/ 子目录（该结构只在诊断包内有），kern.log 在 /var/ugreen/log/ 平级或 /var/log/，pstore 空 |

## 根因
保险箱加密数据块损坏：异常断电/不安全关机导致写入中断（torn write），一批文件（58 个，连续 ID 段）的密文块写一半掉电；RAID1 两块盘同步写入同样坏数据 → 镜像冗余救不了；AEAD 认证失败即拒绝解密，**损坏不可逆**。密钥/卷配置无恙（否则整个保险箱全废，不会只坏 58 个）；盘体媒体损坏排除（SMART 关键项全 0 + [UU]）。

## 结论
- 58 个文件加密块损坏，无备份则无法恢复（AEAD 设计使然，非产品缺陷）。
- 次要嫌疑：非 ECC 机型内存 silent corruption（页缓存bit翻转后同步镜像到双盘，指纹同为双盘同坏+SMART 全绿）——若断电史查无实锤，kern.log 补查 mce/EDAC。
- 伴发 RGA 报错与本案无关，勿向客户展开。

## 待办
- ~~断电史排查~~ 方向已实锤：last -x 见两个异常重启簇 + 零 shutdown 记录（详见时间线步骤 8）；pstore 空、syslog 路径不存在，改 journalctl 取权威开机史（待小陈执行）
- 时间关联：vault_serv.slog 首次/最近 corrupt block 时间 vs 10-17 / 10-23 两个掉电簇（关键一步，待执行）
- 受损面：`find /volume* -maxdepth 2 -iname "*vault*"` → `du -sh` + 文件计数，算 58/总数比例
- 客户话术：待小陈确认后出（口径=损坏不可逆+无备份找不回+后续 3-2-1+避免异常断电）
- ~~TAPD 提单~~ 已生成（2026-10-25，标题：【国内客户 0142 保险箱】保险箱内文件移出失败提示"获取文件信息失败"，vault_serv 报 998 条加密块认证失败）

## 备注
- vault_serv AEAD 判定模式已沉淀进 ugreen-diag-analysis 技能（2026-10-25）。
- 该机型 RK3588 非 ECC；如后续其他 RK3588 机型出现同类"双盘同坏+SMART 全绿"，优先回溯掉电/UPS/电源环境。
