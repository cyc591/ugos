# 案例：UGACL 特性位丢失导致创建共享文件夹 1053

**日期**：2026-08-11
**设备型号**：DXP8800-E73D
**固件版本**：ugos-pro v1.11.39
**数据规模**：/volume1 上有 14.38 TiB（LejuTankshare）+ @home 结构
**工程师现场判定**：误判为 quota 损坏，建议走 `btrfs quota rescan` 路径
**开发复盘修复**：5 分钟定位 + 10 分钟修复，根因为 btrfs UGACL 特性位丢失

## 症状

```
filemgr_serv[xxxxx]: ERROR ... ugacl/ugacl.go:493 set perm error [/volume1/123]
filemgr_serv[xxxxx]: ERROR ... sharedfdr/entry.go:689 Err - code: 1053, message:
  Operation failed. Insufficient volume capacity or directory quota: operation failed
filemgr_serv[xxxxx]: ERROR ... sharedfdr/entry.go:619
  cmd: /usr/bin/btrfs qgroup clear-stale /volume1 fail,
  stdout: Delete stale qgroup 0/271,
  stderr: WARNING: qgroup data inconsistent, rescan recommended
          ERROR: cannot delete qgroup 0/271: Device or resource busy,
  err: exit status 1
```

Web UI 反复尝试创建共享文件夹 "123" 均失败。

## 工程师现场排查（走过的弯路）

### 误判为 quota 损坏

| 步骤 | 命令 | 结论 |
|------|------|------|
| 1 | `btrfs qgroup show /volume1` | 列出 0/5, 0/256, 0/268, 0/269，**无 0/271** |
| 2 | `btrfs qgroup show -p /volume1` | 同上，无 0/271 |
| 3 | `btrfs subvolume list /volume1` | 列出 256, 268, 269，**无 271** |
| 4 | 推测 0/271 是 orphan | 推断 `clear-stale` 受 block 影响 |

**错点**：把 "ug quota tree not found" 当成 quota 引擎故障。

### 给出错误建议

- ❌ `btrfs quota disable` 绕道 → 反而触发新错误 "ug quota tree not found"
- ❌ `btrfs quota enable` + `quota rescan` → 返回 "Operation not supported"
- ❌ 反复 `enable/disable` 切换

### 现象间的误导关联

```
表面现象链（误导）：
  qgroup 0/271 残留 → clear-stale busy → 1053
                       ↓
              推测 quota 元数据损坏
                       ↓
              推荐 quota rescan（需 20~30h）
                       ↓
              实际 "Operation not supported" → 死局
```

## 开发复盘：真实修复路径

### bash 历史时间线

```bash
# 10:24 - 10:27  诊断与释放锁
10:24:03  sudo lsof | grep $BTRFS_UUID
10:25:33  sudo umount /dev/mapper/ug_106686_1780286187_pool1-volume1      # 失败（被 Docker 占用）
10:26:04  sudo lsof /dev/mapper/ug_106686_1780286187_pool1-volume1
10:26:55  sudo systemctl stop docker
10:27:04  sudo systemctl stop docker_src
10:27:14  sudo systemctl stop docker_serv
10:27:18  sudo systemctl stop docker                                       # 多次尝试确保彻底停
10:27:38  sudo umount /volume1                                              # 现在能卸了
10:27:46  sudo mount | grep volume1                                        # 验证

# 10:28 - 10:29  核心修复
10:28:13  sudo btrfstune --ugacl 1 /dev/mapper/ug_106686_1780286187_pool1-volume1  ⭐ 关键命令
10:28:18  sudo btrfstune --ugacl 1 /dev/mapper/ug_106686_1780286187_pool1-volume1  # 重复确认
10:28:47  sudo btrfs ins dump-super /dev/mapper/ug_106686_1780286187_pool1-volume1  # 校验 ugacl 特性位
10:29:42  sudo btrfs ins dump-super /dev/mapper/ug_106686_1780286187_pool1-volume1
10:29:46  reboot

# 10:31 - 10:39  重启后验证
10:31:31  cd /volume1/
10:31:32  ls
10:31:39  ugacltool get LejuTankshare/
10:31:52  ugacltool get aa
10:32:00  touch test
10:32:05  touch test1
10:32:32  ugacltool get test
10:32:57  ugacltool add LejuTankshare group:admin:allow:rwxpdDaARWc--:-fd-
10:33:01  ugacltool add LejuTankshare group:admin:allow:rwxpdDaARWc--:-fd-
10:33:09  ugacltool get LejuTankshare/
10:33:35  rm -f test
10:33:39  rm -f test
10:33:48  ugacltool addace LejuTankshare "user:test:allow:rwx------RWc--:------"
10:34:38  ugacltool get LejuTankshare/
10:35:09  sudo mount | grep volume1
```

## 真实根因

**btrfs 文件系统的 UGACL 特性位丢失**。

`btrfstune --ugacl 1` 是关键命令：

- 启用绿联自研 ACL 系统（UGACL）的 btrfs 内核特性位
- 启用后自动创建 `ug quota tree`（UGOS Pro 专属元数据树）
- 必须 unmounted 状态下执行
- 需要先停 Docker 系服务以释放 /volume1 挂载锁

### 为什么"quota 损坏"假象会出现

```
UGACL 特性位丢失
  ↓
ug quota tree 不存在（因为它依赖 UGACL 特性）
  ↓
btrfs 工具检测不到 ug quota tree，回退到 legacy quota tree
  ↓
"WARNING: __qgroups_search: ug quota tree not found, trying legacy quota tree"
  ↓
legacy quota tree 上看到 0/271（其实是 historical 残留或 garbage entry）
  ↓
clear-stale 尝试清理 → "Device or resource busy"
  ↓
filemgr_serv 拿不到正确 qgroup → set perm fail → 1053
```

**所有"quota 引擎问题"都是 UGACL 缺失的**症状**，不是**原因**。

## 修复时间

- 工程师现场：~1 小时（误判方向）
- 开发真实修复：~5 分钟（定位 + 修复 + reboot + 验证全流程）
- 时间差主要在根因识别

## 经验教训

1. **不要被 1053 的提示文案误导**——"Insufficient volume capacity or directory quota"在 UGACL 缺失场景下完全是误导，实际跟容量或配额无关
2. **不要优先 `quota rescan`**——UGACL 缺失时 rescan 直接 "Operation not supported"，且大卷 rescan 浪费时间
3. **`ug quota tree not found` 是 UGACL 特性位的直接信号**，应直接走 `btrfstune --ugacl 1`
4. **必须先停 Docker**——Docker 容器挂在 /volume1 子目录会阻止 umount，导致后续命令全部失败
5. **btrfstune 的 man page 应作为工程师首选参考**，而不是 quota 相关命令
6. **小技巧**：`btrfs inspect-internal dump-super | grep -i ugacl` 是验证特性位是否启用的标准方法

## 修复后的预防

- 在 NAS 升级/降级/恢复固件后，验证 UGACL 特性位是否保留
- 写监控脚本定期检查：
  ```bash
  #!/bin/bash
  fs=$(btrfs filesystem show /volume1 2>/dev/null | awk '/pool1-volume1/ {print $NF}')
  ugacl=$(btrfs inspect-internal dump-super "$fs" 2>/dev/null | grep -c ugacl)
  if [ "$ugacl" -lt 1 ]; then
      logger -t ugacl-monitor "ALERT: UGACL feature flag lost on /volume1!"
  fi
  ```

## 后续工单模板建议

工单标题：`UGOS Pro 创建共享文件夹 1053 - UGACL 特性位丢失`

根因描述：btrfs 文件系统 UGACL 特性位未启用，导致 ug quota tree 不存在。

修复命令：
```bash
systemctl stop docker docker_src docker_serv
umount /volume1
btrfstune --ugacl 1 /dev/mapper/ug_<poolid>_<volumesetid>_pool1-volume1
reboot
```

预计工时：30 分钟（含 reboot + 验证）

## 参考

- 技能文档：`SKILL.md` 排查场景 F
- 长期记忆：`.workbuddy/memory/MEMORY.md`
- 每日日志：`.workbuddy/memory/2026-08-11.md`