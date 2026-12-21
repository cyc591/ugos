# UGOS Pro 异常关机检测机制

## 标志文件

- **路径**：`/var/cache/ugos/.last__safe_shutdown`
- **作用**：系统正常关机前由 `ctl_serv` 或 `shutdown.go` 写入
- **内容**：正常关机时的时间戳（Unix timestamp）
- **判定逻辑**：启动后 `entry_serv` 检测文件是否存在
  - 存在 → 上次是正常关机
  - 不存在 → 判定为"异常关机"，触发 `abnormal_shutdown` 通知

## 正常关机流程

1. 用户/系统发起关机指令
2. systemd 广播关机信号 → 各服务收到 SIGTERM
3. Docker daemon 先停止所有容器 → `Daemon shutdown complete`
4. PostgreSQL (`ugreen-psql`) 收到 smart shutdown → `received smart shutdown request`
5. `log_serv` 写入 "System shutdown" 日志
6. `ctl_serv` / `shutdown.go` 调用 `NormalFlag()` 写入 `.last__safe_shutdown`
7. 内核卸载文件系统 → 断电

## 关键日志模式

### 正常关机（从 journal-5days.log）
```
dockerd: Daemon shutdown complete
ugreen-psql: received smart shutdown request
log_serv: insertLog control_panel System shutdown.
```

### 异常关机通知触发
```
entry_serv: grpc server recv SendMessage, req: app_id:"com.ugreen.ctlmgr" body:"abnormal_shutdown"
```

### 标志文件缺失
```
ctl_serv: ERROR GetLastShutdownTime open /var/cache/ugos/.last__safe_shutdown: no such file or directory
```

### 内核启动
```
kernel: Booting Linux on physical CPU 0x0000000000
```

## 已知问题

### 假阳性场景

**场景 A：定时关机 + 标志文件写入失败**
- 系统执行了完整的正常关机流程（Docker 停止 → DB 停止 → 日志记录）
- 但 `/var/cache/ugos/` 目录在关机过程中被提前卸载，导致 `.last__safe_shutdown` 未能成功写入
- 后果：下次启动时被判定为异常关机

**场景 B：/var/cache 使用 tmpfs**
- `/var/cache` 在某些配置下使用 tmpfs（内存文件系统）
- 关机时 tmpfs 内容自然丢失
- 标志文件随之丢失 → 每次启动都被判异常

**场景 C：固件 Bug**
- `shutdown.go` 的 `NormalFlag()` 写入逻辑有缺陷
- 在特定条件下（如 systemd 关机超时）标志文件写入被跳过
