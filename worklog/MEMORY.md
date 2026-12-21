# 项目长期记忆（小陈 / 绿联 NAS FAE）

建立于 2026-09-24。本目录为综合工作空间，覆盖客户工单排查、自研工具链迭代与综合支撑事务。长期有效的个人偏好写在 ~/.workbuddy/MEMORY.md，此处只记项目上下文。

## 岗位与技术栈
- 绿联 UGOS Pro 售后 FAE + 综合支撑岗。机型：DXP8800（自用 DXP8800-E73D，v1.11.39）、DXP4800PLUS、DXP6800PRO、DXP4800GT、DH4300PLUS（RK3588C）。
- 底层栈：Debian 12、OverlayFS（/rom 为 squashfs 只读基层）、btrfs（quota / UGACL / qgroup）、ext4、XFS、mdraid、LVM、Docker、SMB、squashfs、RK3588 嵌入式调试。
- 分层排障路径：systemctl status → exit codes → ExecStart → bash -x → 库错误 → 文件系统层（squashfs / overlay）。

## 工单主链路
企微接收客户 .tgz 诊断包（Temp 暂存 → .tgz.temp 后缀 → 重名加 (1)）→ 解压解析 → 根因定位 → TAPD 提 bug 单 → 客户面向话术 → 归档。**归档 = 仅内部 HTML 共享知识库（2026-09-24 小陈明确：不发文档给客户，客户版 docx 只在他明确要求时才生成）**。敏感升级走钉钉群。

## 已成型根因回路
- UGOS @appstore SQLite 库损坏 → 应用静默失败（接口仍返 200）：日志报 `database disk image is malformed` 即锁定具体库文件（syncbackup 的 phone.db=手机备份索引）；判定法=逐个 `PRAGMA integrity_check` + db mtime 与服务活动矛盾交叉验证；处置=停服务→坏库改名留档→重启重建（记录清零、文件不动、会重传一轮）。2026-10-23 shangguobin 实证（page 3635-3652 成片 btree 坏，.recover 导入报单条 SQL logic error 时直接重建更稳）。
- 异常重启 / 缩略图失效：异常关机 → eMMC 系统分区 squashfs xz 解压损坏 → thumb_serv、p2pd 组件崩溃。
- /tmp 撑满 → ImageMagick 孤儿文件 → cpmv_srcf 写不进 → src cannot be empty。
- DDNS 更新失败 → Cloudflare API 鉴权 / 网络链路（DNS、TCP、curl 探测）。
- XFS 元数据损坏 → xfs_repair -L 强制清日志，先评估目录结构保留情况。注意 xfs_repair -e 是遇错即停探伤模式（非修复），-n 只读全检，无参才是真修；`Maximum metadata LSN ahead of log`+`Format log to cycle N` = xfs_repair 自动重格式化日志，**不需要 -L**；quota 计数不符重挂载自动重建（quota info regenerated on next quota mount）。
- SATA 链路层不稳（dmesg `link slow to respond` 反复 + 6G→1.5G→UDMA/100 自动降档，无 failed command/SError/medium error）→ 优先查线缆/笼子/供电；盘体终判看 SMART 增长项（CRC 涨=线，Reallocated/Pending 涨=盘）；RAID 降级 recover 期间禁 smartctl -t long、防第二块再掉。2026-10-24 DXP4800-9568 实证（sdb 盘体故障）。
- ext4 块位图校验和损坏 → e2fsck/tune2fs/debugfs 加载位图全失败 → 启动死锁（e2fsck 报 "Error initializing quota context: Block bitmap checksum does not match bitmap" 即退，exit 8）。破局：debugfs -n -w -R "feature -quota" 摘特性位绕开位图 → e2fsck 全量修（Pass5 重建位图）→ tune2fs -O quota 恢复 → 二次验证。2026-10-23 xianwls DXP4800 实证，0 bad blocks。
- RAID5 + ext4 大卷写满（>95%）→ 文件碎片化 → SMB 吞吐腰斩（800 → 300-600MB/s）。
- 文件管理解压"失败"= jobmgr 看门狗误报：14.6GB 级大包 filemgrunpack 前 30 秒无进度回调（batchWorkers:0 单线程+HDD 机械盘）→ jobmgr 报 `jobmgr decompress task has no callback in 30s`（task.go:577/303）并推失败 toast，但**不杀进程**，作业后台继续直至自行退出。实证：2026-10-23 耳朵同 DXP4800-EDT（0142）D.zip 21:56:37 判失败后后台跑到 21:58:48、创建 2712 条目，客户 22:04 把内容整体改名归档实际使用。深挖双证据：jobmgr_serv.slog cgroup 生命周期（"cgroup is empty"=自行退出）+ journal index_serv CREATE 事件计数。绕行=SSH 7z x；提单方向=动态超时/保活/失败前探活。
- 保险箱加密数据损坏（vault_serv `corrupt block ... cipher: message authentication failed`，file.go:211）= AEAD 认证失败=底层密文块损坏，客户端"获取文件信息失败"；只坏部分文件=密钥/配置无恙；双盘 SMART 全绿+RAID [UU] 排除盘体；受损句柄 ID 成连续段+双盘同步坏（RAID1 镜像写同区坏数据冗余无效）= 异常断电 torn write；加密损坏不可逆，无备份恢复不了；断电史 syslog 常不在 /var/ugreen/log，改 log/kern.log（ramoops/ug_wdt）+ pstore + last -x reboot。2026-10-25 root@hu 实证（58 文件/998 条）。RK3588 `RGA_MMU unsupported memory larger than 4G` 是伴发噪声，与移出失败无因果。
- x86 机型异常关机/kernel panic：**先读诊断包 `pstore/ug_reset_reason.log`**（NORMAL vs FAULT/kernel_panic vs UNKNOWN 无痕；`software wrote 0x6 to 0xCF9`=panic 软件复位非掉电），panic 现场在 `pstore/<日期>_<时间>/dmesg-ramoops-*`（检索须排除 ug_wdt 喂狗行刷屏）。硬锁死签名：`watchdog: hard LOCKUP` + RIP 停在驱动 IRQ handler = 中断处理死循环；前奏 `rcu_preempt stall` + 多 CPU `soft lockup stuck for NNs` 级联。GPF 签名：`Oops: general protection fault ... non-canonical address` + `Fatal exception in interrupt` = 中断上下文野指针，RIP 落调度器=数据结构被踩。UNKNOWN 无痕事件（无 panic/无 ramoops/无关机序列）= 硬掉电或 hang 死，用最后 ug_wdt 喂狗时间+178s 超时反推死亡时点，需客户电力信息定性。2026-10-25 双实证：DXP4800GT-0A5C（升级 0142 后两次 CPU1 卡死 amdgpu IH 环，`vega10_ih_get_wptr`/`amdgpu_ih_decode_iv_helper`，Raven APU 集显）；DXP4800-0D830/RickyNAS（10-24 空闲态调度器 `sched_balance_update_blocked_averages` GPF panic、18.6 天长跑；10-25 无痕复位待电力信息）。`psp gfx LOAD_TA failed (0x7)` 是 Raven 固有噪声；EDAC 零纠错可排除内存；同内核不同 panic 形态不并单。

## 自研工具链
- ugreen-Log-Analyzer：Go 1.24.2，123 条诊断规则，3.9MB，持续补充规则。
- ugreen-TGZ-Monitor：Python + tkinter + PyInstaller，v1-v14；监控企微缓存目录，同日多包去重只显示计数+日期，CTRL+L 打开最近解压目录，仅不可恢复错误弹窗。日志在 %APPDATA%\ugreen-tgz-monitor\。
- WorkBuddy：NAS SSH 客户端，Python 3.13 + PyInstaller 6.11.1 + pywebview 6.2.1 + WebView2 + 裸 JS/CSS/HTML；dev-kit 手术式重建，交付目录只留 1 个 exe，历史版本进 backup\。
- 公司规范：exe 统一 "ugreen-" 前缀；EDR 拦截注册表 Run 键，自启方案需绕开注册表。

## 综合支撑事务
TAPD 周闭环；助理工程师 A1/A/B 四天轮换排班（Excel，先确认颜色/统计行/公式规则）；用户组职责分配；公共邮箱分诊；企微接待；FAE 内训（AI 基础：token / API / 主流模型与工具）；考核题库；客服回复质检（漏回巡查，个人接待量 <85% 团队均值时从均值核算中剔除）。

## 进行中（2026-09）
- 个人 NAS volume1（btrfs pool1）extent 泄漏：df 3.4T / du 613G，差额约 2.8T，伴 qgroup ref underflow；隐藏子卷 @aiconsole/@appstore/@exif/@home/@search/@thumbnail；davinci-resolve-db（PostgreSQL）容器在卷上，reclaim 前必须先备份数据目录。
- Docker data-root 已迁 /volume4/@docker，bridge 网络冲突已处理。
- LarexChen 工单：6 盘 RAID5 ext4 73T 99% 满，方案收敛中，需客户话术 + 预防建议。
- DXP4800GT/DXP6800PRO 缩略图故障、Cloudflare DDNS 失败，两单并推。
- 绿联云 iPhone 备份链路梳理（iCloud 优化存储是否占用本地空间）。
- AI 培训 PPT + 配套题库，按截图迭代。

## 已固化产品行为（实测）
- 绿联云音乐歌词优先级（2026-10-21 小陈实测）：同名同目录 LRC 文件 > 内嵌歌词。两者并存时显示 LRC 文件内容，内嵌仅兜底。LRC 必须真 .lrc 后缀且与音频同名同目录，否则读不到。

## 助理通知话术模板（2026-09-24 小陈定稿，以后按此格式）
开头「@助理工程师 【通知同步一则信息】」；正文三段：背景与典型提示原文（附截图）→ 恢复/推送时间预期 → 客服口径（直接写「您好，……建议您……」的引用式客户话术）；末尾「注:」写兜底路径（推送后仍异常 → 转接工程师按正常流程收集日志跟进）；附关键版本号等硬信息。对内措辞用「可统一按以下口径回复」，平级知会语气，不用命令式。

## 工单区分机制（2026-09-24 建立）
本会话窗口为多客户并行对接窗口，唯一区分依据是工单标签 `[客户标识|机型尾号]`。规则、提问格式、状态定义见 TICKETS.md；每个标签在 `tickets/<标签>.md` 建独立单页，记录环境、现象、排查时间线、结论。工单事实以单页为准，不以聊天窗口为准（单会话上下文会压缩）。客户标识一律脱敏，不写真名全称、手机号、完整 SN。

## 归档格式规范（2026-09-24 小陈定稿）
归档 HTML 按 `D:\桌面\workbuddy归档\<分类>\` 既有模板格式生成（参考：02_磁盘与文件系统\2026-06-09_文件消失排查.html）：标题+meta 行 → 问题摘要 box → 一、排查过程（编号小节，每步命令 pre 块+发现/结论表格）→ 二、排查结论（#/证据/结论表格+绿黄红 tag）→ 三、后续安排 → 补充/经验沉淀 box。命名 `YYYY-MM-DD_主题.html`。**命令窗口必须白底浅灰（pre #f7f7f5 深色文字），不要黑底**。SOP 化：每步命令可直接复制照做。

## 协作偏好（本项目内同样适用）
分析类问题结论先行、默认砍命令块；长时运行命令 nohup 后台 + 日志 + 监控指令；命令优先只读安全；客户话术与内部术语笔记分开；增量迭代一次一个问题，确认后再推进；中文交流，称呼"小陈"。
