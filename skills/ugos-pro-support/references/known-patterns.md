# UGOS 异常关机 — 已知模式库

## 模式 1：正常关机被误判为异常（假阳性）

**特征**：
- 内核启动前 10 分钟内存在完整的正常关机信号（Docker/DB/System shutdown）
- kern.log 无 panic
- `last__safe_shutdown` 文件缺失
- `abnormal_shutdown` 通知在启动后触发

**根因**：标志文件写入失败（tmpfs / 提前卸载 / 固件 bug）

**用户话术**：
> 您好，经过日志分析，您的 NAS 在当天 [时间] 执行了一次正常的关机流程（Docker、数据库等服务均已正常停止），并非异常断电或硬件问题。通知中的"异常关机"是系统的误判，不影响数据安全和设备稳定性。如果此后频繁出现类似通知，建议检查是否有定时关机任务，并可尝试升级到最新固件。

---

## 模式 2：内核崩溃（Kernel Panic）

**特征**：
- kern.log 包含 "Kernel panic" 或 "Oops"
- 内核启动前无正常关机信号
- 可能有 "Call trace" 堆栈信息

**根因**：内核模块冲突、驱动 bug、内存故障

---

## 模式 3：真实断电（Power Loss）

**特征**：
- 内核启动前无任何关机信号
- 日志突然中断（前一秒还在正常运行）
- 无 kernel panic
- 可能有 UPS 日志中的 "on battery" 记录

**根因**：电源线松脱、断路器跳闸、无 UPS 保护

---

## 模式 4：Docker 容器阻止关机超时

**特征**：
- 日志显示有容器未能及时停止
- systemd 可能记录了 shutdown timeout
- 最终被 systemd 强制 kill

---

## 模式 5：过热关机

**特征**：
- 内核日志中的 thermal zone 温度接近临界值
- 可能有 "critical temperature reached" 类日志
