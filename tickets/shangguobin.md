# 工单：shangguobin（syncbackup 手机备份异常）

- **客户标识**：shangguobin（hostname）
- **机型/SN**：待补
- **系统**：UGOS Pro
- **接报时间**：2026-10-23
- **现象**：客户反馈手机录音自动备份异常

## 环境

- syncbackup 应用 DB 目录：`/volume1/@appstore/com.ugreen.syncbackup/db/`（localevent202505.db / mini_program.db / phone.db / pic.db / syncbackup.db / sync.db / wechat.db）
- 备份内容：华为手机（NOH-AN00）通话录音 .m4a → `/home/<uid>/电脑程序备份/手机录音.../2025年10月份手机（自动备份）`

## 时间线

- 18:40：syncbackup_serv 日志刷 `database disk image is malformed`（dao.go:133 / upload.go:51），手机录音登记查询全失败，upload 接口仍返 200 = 静默失败。
- 18:43：syncbackup.db integrity_check = ok，排除；锁定 phone.db（mtime 停更在 10-20，与服务持续活动矛盾）。
- 18:45：phone.db integrity_check = malformed，page 3635–3652 成片 btreeInitPage 失败（14.9MB 库尾部区域损坏）。
- 18:45：原库已备份至 /tmp/phone.db.bak；`sqlite3 .recover` 导入时报单条 SQL logic error，恢复成果待验证（/tmp/phone_recovered.db）。

## 结论

（待换库验证后回填）

## 注意

- 日志含客户手机号与通话对方号码，客户可见材料严禁引用。
- /tmp 下备份文件重启即失，收尾前转存持久卷。

## 时间线（续）

- 19:11：采用重建方案——停 syncbackup_serv → mv phone.db 为 phone.db.corrupt.bak → 启动服务自建空库。待验证日志无 malformed + 手机端备份恢复。
- 遗留：/tmp 下两个临时备份文件重启即失；phone.db.corrupt.bak 建议保留一周后清理。
- 已知副作用（已向客户预防）：备份记录清零，手机端历史录音会重传一轮，NAS 已存文件不受影响。

## 结论（2026-10-23 收口）

- 根因：com.ugreen.syncbackup 的 phone.db（手机备份索引库）尾部页区（page 3635-3652）btree 损坏，库自 10-20 起停止更新，导致手机录音备份登记查询全部失败；upload 接口仍返 200，属静默失败。
- 处置：停 syncbackup_serv → 坏库改名 phone.db.corrupt.bak 留档 → 重启服务自建空库 → 客户手机端备份恢复正常（19:11）。
- 副作用：备份记录清零，历史录音重传一轮；NAS 已存文件不受影响。
- 状态：已结单（客户确认正常）。phone.db.corrupt.bak 建议一周后清理。
