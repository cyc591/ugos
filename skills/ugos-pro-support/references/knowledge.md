# UGOS Pro 系统知识库

> 绿联 DXP 系列 NAS 操作系统，基于 Debian 12 (Linux Kernel 6.1.27)，GCC 12.2.0
> 学习时间：2026-06-09
> 来源：官方知识中心、教程中心、社区论坛、知乎/搜狐等教程文章

---

## 一、系统概述

UGOS Pro 是绿联 2024 年 5 月推出的全新 NAS 操作系统，基于 Debian 底层完全重构。适用于 DXP2800、DXP4800、DXP6800、DXP8800 系列，以及升级了 UGOS Pro 的 DH2600、DX4600 系列。

### 系统底层
- Linux 内核：6.1.27
- Debian 版本：GCC 12.2.0-14
- GNU 工具链：Binutils 2.40
- 存储卷路径：`/volume1/`, `/volume2/` 等
- Docker data-root：默认 `/volume1/docker`（取决于共享文件夹 docker 所在存储空间）

---

## 二、默认必装应用（8个，不可卸载）

| 应用名称 | 功能说明 |
|---------|---------|
| **控制面板** | 系统设置中心，用户/权限/网络/安全/终端机等全局配置 |
| **文件管理器** | 文件和文件夹管理，支持挂载、解压、权限分配、回收站 |
| **存储管理器** | 存储池、存储空间、RAID、SSD缓存、硬盘管理 |
| **任务管理器** | 系统资源监控、进程管理 |
| **帮助中心** | 在线帮助文档入口 |
| **全局搜索** | 全文搜索，支持索引白名单配置 |
| **日志中心** | 系统日志查看与管理 |
| **应用中心** | 应用的安装、卸载、更新管理 |

---

## 三、可选安装应用

### 1. 影视中心 (Video Center)
- **媒体库管理**：添加媒体库，设置刮削源（TMDB + 智能识别/豆瓣）
- **海报墙**：自动生成电影海报墙，支持大/中/小图、列表/海报模式
- **刮削源配置**：TMDB API 密钥配置 + HOSTS 配置（解决国内网络问题）
- **播放能力**：4K原盘(BDMV/ISO)、杜比视界、软硬解切换、外挂字幕
- **权限管理**：按媒体库/用户设置访问权限
- **合集功能**：同系列电影自动归入合集

### 2. 相册 (Photos/Album)
- **8种AI模型**：人物识别、文字识别(OCR)、相似/重复照片识别、场景/物体识别、宠物识别、敏感内容识别、画面识别、自定义学习
- **宝宝相册**：自动识别宝宝照片并汇总
- **多条件相册**：按时间、地点、人物等多维度创建
- **语义搜索**：自然语言搜图（如"夏天的海边日落"）
- **AI模型自定义训练**：支持导入第三方模型包
- **设置路径**：工具箱 → 设置 → 智能设置

### 3. 音乐 (Music Player)
- 本地音乐库管理
- 支持多种音频格式播放

### 4. 同步与备份 (Sync & Backup)
- **同步**：本地绿联云 ↔ 远程绿联云双向同步
- **备份目标**：本地NAS、远程文件服务器、PC电脑、移动设备
- **管理员模式**：可查看/管理其他用户的同步备份任务
- **设备管理**：添加/删除设备连接

### 5. Docker
- **容器管理**：创建、启动、停止、删除容器
- **镜像管理**：搜索、下载、导入/导出镜像
- **路径规则**：`/volume1/docker`、`/volume2/docker`（取决于 docker 共享文件夹所在存储空间）
- **SSH 支持**：完全开放 SSH 权限，可 `sudo -i` 进入 root
- **Docker Compose**：内置支持 YAML 编排（可配合 Portainer 使用）
- **Portainer 部署**（推荐）：
  ```bash
  docker run -d --restart=always --name="portainer" \
    -p 9000:9000 \
    -v /volume1/docker/data:/data \
    -v /var/run/docker.sock:/var/run/docker.sock \
    6053537/portainer-ce
  ```

### 6. 虚拟机 (Virtual Machine)
- **仅 DXP 系列支持**（DH 系列不支持）
- 向导式部署：设置名称、类型、CPU/内存、磁盘空间
- 支持 Windows/Linux 等操作系统

### 7. 下载中心 (Download Center)
- 基础下载功能
- PT/BT 下载支持
- 普通用户仅基础下载 + 路径/监测/超时设置
- 管理员：PT参数配置、上下行速度限制、全局/单用户并发数

### 8. 网盘工具 (Cloud Drive Tools)
- 云存储同步（百度网盘、OneDrive 等第三方云盘）

### 9. 安全管家 (Security Manager)
- 实时文件防护监控
- 主动病毒查杀
- IP 自动封锁（多次错误登录后自动封禁）
- 防火墙规则配置
- DOS 攻击防护

### 10. DLNA
- 媒体流式传输协议
- 局域网内投屏到电视/音响等设备

### 11. 文本编辑器 (Text Editor)
- NAS 上直接编辑文本文件

### 12. 版本资源管理器
- 文件版本历史管理

### 13. 保险箱 (Vault)
- 加密存储空间
- 密钥文件保护

### 14. 快照 (Snapshots)
- Btrfs 文件系统快照功能

### 15. 迅雷 (Thunder Download)
- 迅雷远程下载集成

### 16. SAN Manager
- SAN 存储网络管理

### 17. 漫画 (Comics)
- 漫画阅读器

### 18. 在线文档 (Online Docs)
- 在线文档编辑

---

## 四、控制面板 (Control Panel) 详细设置

### 4.1 用户管理
- **用户创建**：普通用户/管理员角色，启用个人文件夹
- **用户组管理**：创建用户组，批量分配权限
- **权限继承**：用户加入组后自动继承组权限
- **存储配额**：按用户/用户组设置存储空间限额

### 4.2 权限管理
- **权限优先级**：禁止访问 > 读写 > 只读
- **多组冲突**：用户属多个组时，禁止访问优先级最高
- **共享文件夹权限**：精细控制读/写/禁止
- **隐藏无权限文件夹**：建议开启，提高安全性

### 4.3 网络设置
- 网络接口配置
- DNS 设置
- 代理设置

### 4.4 文件服务
- SMB 3.0 多通道
- FTP
- NFS
- WebDAV
- Rsync

### 4.5 终端机与 SSH
- SSH 开关（端口可自定义，默认22）
- Telnet 开关

### 4.6 安全性
- 防火墙：指定 IP 访问、端口管控
- IP 自动封锁：多次错误登录自动封禁
- DOS 攻击防护
- 安全认证：美国、欧盟、国家、360安全测试认证

### 4.7 通知设置
- 系统通知配置

### 4.8 UGREENlink 远程访问
- 无需公网 IP
- 无需端口转发
- 通过 UGREEN link ID + 本地帐号访问
- 加密传输

---

## 五、文件管理器 (File Manager) 详细操作

### 5.1 文件夹三层架构
| 类型 | 说明 |
|------|------|
| **个人文件夹** | 归属用户个人，可共享给他人（出现在分享目录） |
| **共享文件夹** | 多用户共享，精细权限控制 |
| **用户文件夹** | 仅管理员可见，每个用户的个人文件夹 |

### 5.2 核心操作
- **新建共享文件夹**：文件管理器 → 共享文件夹 → "+"
- **连接网络文件夹**：挂载 SMB/NFS 等远程共享
- **回收站管理**：按文件夹启用回收站（⚠️务必开启）
- **ISO 挂载**：直接装载 ISO 镜像
- **压缩包解压**：支持 zip、7z、tar、gz、tgz、rar、iso
- **权限分配**：右键属性 → 权限设置
- **网上邻居隐藏**：新建共享文件夹时建议勾选

---

## 六、存储管理器 (Storage Manager)

- **存储池**：多硬盘组成存储池
- **存储空间 (Volume)**：在存储池上划分，路径 `/volume1/`, `/volume2/`
- **RAID 配置**：支持多种 RAID 级别
- **SSD 缓存**：加速读写性能
- **外置存储**：USB/移动硬盘管理

---

## 七、应用中心 (App Center)

- **安装格式**：仅支持 UPK 格式
- **手动安装**：右上角「手动安装」按钮
- **更新策略**：
  1. 自动更新所有应用的重要版本
  2. 自动更新所有应用
  3. 自定义（按应用分别设置）
- **存储位置**：可设置默认存储空间，建议选 SSD 存储池
- **权限**：仅管理员可使用应用中心
- **管理员独享应用**：控制面板、存储管理器、任务管理器、日志中心、安全管家、Docker、DLNA、虚拟机、内容搜索、应用中心
- **普通用户可用应用（11个）**：文件管理器、帮助中心、版本资源管理器、网盘工具、文本编辑器、音乐、影视中心、相册、全局搜索、同步与备份、下载中心

---

## 八、系统磁盘与存储架构

### 8.1 系统盘（内置 SSD / eMMC）
> DXP4800 Pro 使用 119.2GB 内置 NVMe SSD；无内置 SSD 的型号使用 eMMC

系统盘分区结构 (以 DXP4800 Pro 为例，nvme2n1 119.2GB)：

| 分区 | 大小 | 挂载点 | 用途 |
|------|------|--------|------|
| p1 | 256MB | `/boot` | 引导分区，含内核(bzImage) |
| p2 | 2GB | - | 恢复/备份系统 |
| p3 | 10MB | `/mnt/factory` | 出厂配置（序列号、MAC等） |
| p4 | 2GB | `/rootfs` | 根文件系统基础镜像 |
| p5 | 2GB | `[SWAP]` | 交换分区 |
| p6 | 4GB | `/ugreen` | 绿联系统应用与配置 |
| p7 | 109GB | `/overlay` | OverlayFS 持久化数据层 |
| p128 | 239KB | - | GPT 分区表备份 |

### 8.2 根文件系统分层架构
UGOS Pro 使用 **OverlayFS + Loop 镜像** 的分层设计：

| Loop 设备 | 大小 | 挂载点 | 内容 |
|-----------|------|--------|------|
| loop0 | 755.1MB | `/rootfs/base` | 基础系统镜像 (squashfs) |
| loop1 | 76.6MB | `/rootfs/kernel` | 内核模块 |
| loop2 | 78.6MB | `/rootfs/apt` | APT 包管理 |
| loop3 | 128.2MB | `/rootfs/fw` | 固件/驱动 |
| loop4 | 4KB | `/rootfs/oem` | OEM 定制 |

> 底层 squashfs (只读) + /overlay (可写层) = 最终根文件系统

### 8.3 存储池架构
```
数据硬盘 → mdraid (mdX) → LVM (ug_<UUID>_<ts>_pool<N>-volume<N>) → /volume<N>
```

| 设备 | 组成 | RAID | LVM 名称 | 挂载点 |
|------|------|------|----------|--------|
| sda 3.6TB HDD | 单盘 | md1 (raid1) | ug_8DEA67_1765962584_pool1-volume1 | `/home`, `/volume1` |
| nvme0n1 238.5GB + nvme1n1 238.5GB | 双盘 | md2 (raid1) | ug_8DEA67_1768870200_pool2-volume1 | `/volume2` |

**命名规则**：
- LVM VG/LV: `ug_<设备UUID>_<Unix时间戳>_pool<池编号>-volume<卷编号>`
- 挂载点: `/home`（个人文件夹）+ `/volume1`, `/volume2`, `/volume3`...

### 8.4 内存交换
- zram0~zram3: 各 965MB，总计约 3.86GB 压缩内存交换

### 8.5 根目录结构速查
```
/                     # 根目录
├── boot/             # 引导文件
├── bzImage           # 压缩内核镜像
├── daemon.json       # Docker 守护进程配置
├── rootfs/           # 根文件系统分层组件 (base/kernel/apt/fw/oem)
├── overlay/          # OverlayFS 可写层
├── ugreen/           # 绿联系统应用主目录
├── rom/              # ROM 固件
├── volume1/          # 存储池1挂载点
├── volume2/          # 存储池2挂载点
├── volume3/          # 存储池3挂载点
├── home/             # 用户个人文件夹
├── runtime/          # 运行时数据
├── service_option.json  # 服务选项配置
├── dlna_serv_stop.sh # DLNA 服务停止脚本
├── CODEOWNERS        # 代码所有者文件
├── .stignore         # Syncthing 忽略规则
└── [标准Linux目录]   # bin, dev, etc, lib, media, mnt, opt, proc, run, sbin, srv, sys, tmp, usr, var
```

---

## 九、绿联系统目录详解 (/ugreen/)

### 9.1 /ugreen/ 目录结构
```
/ugreen/
├── @appstore/        # 应用商店管理（应用安装包、版本管理）
├── @cache/           # 系统缓存
├── avatar/           # 用户头像存储
├── .config/          # 系统配置（root:root, 700）
├── data/             # 系统数据（root:root, 700）
├── factory/          # 出厂配置副本
├── guide/            # 新手引导数据
├── guide_icons/      # 引导图标
├── language/         # 多语言包
├── lost+found/       # ext4 文件系统恢复
├── project.json      # 项目配置（归属 linyue）
├── script/           # 系统脚本
├── ssl/              # SSL 证书
├── static/           # 静态资源
├── .ugreen.txt       # 版本标识文件
├── wallpaper/        # 壁纸
└── www/              # Web 前端静态文件
```

### 9.2 应用安装路径规则
- **系统应用管理**：`/ugreen/@appstore/`（应用商店元数据）
- **存储池应用安装**：`/volume*/@AppStore/`（应用实际文件，路径不固定）
- **Docker 数据**：`/volume1/@docker/`（docker data-root，取决于 `/etc/docker/daemon.json`）

---

## 十、数据库访问

| 服务 | 端口 | 数据库 | 用户 | 密码/认证 | 命令 |
|------|------|--------|------|-----------|------|
| **影视中心** | 5433 | video | postgres | `G-2WSX6YJM-$(cat /tmp/factory/sn.txt)` | `PGPASSWORD="G-2WSX6YJM-$(cat /tmp/factory/sn.txt)" psql -h 127.0.0.1 -p 5433 -U postgres -d video` |
| **相册 1.0** | 5434 | photo | postgres | trust | `psql -p5434 -d photo -Upostgres` |
| **相册 2.0** | 5434 | photo2 | postgres | trust | 进入后 `\c photo2` |
| **系统 PostgreSQL** | - | ugreen-psql | - | - | systemd: `ugreen-psql.service` |

---

## 十一、服务与 systemd 对照表

### 11.1 UGOS Pro 核心服务
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `cloud_serv.service` | UGREENlink 云连接（外网穿透） |
| `gateway_serv.service` | 网关服务（nginx 反代入口） |
| `ctl_serv.service` | 控制面板 |
| `entry_serv.service` | 登录/注册入口 |
| `nginx.service` | Web 反代服务器 |
| `ugos_serv.service` | UGOS 核心服务 |
| `ugreen-basic.target` | 绿联基础服务 target |
| `ugbus.service` | 系统总线 |
| `uginit.service` | 初始化服务 |

### 11.2 文件与存储
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `filemgr_serv.service` | 文件管理器 |
| `storage_serv.service` | 存储管理器 |
| `vmnt_serv.service` | 卷挂载管理 |
| `snapshot_serv.service` | 快照服务 |
| `iscsi_serv.service` | iSCSI/SAN 服务 |
| `vault_serv.service` | 保险箱 |

### 11.3 影音娱乐
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `video_serv.service` | 影视中心 |
| `media_serv.service` | 媒体处理（刮削/转码调度） |
| `transcode_serv.service` | 转码服务 |
| `music_serv.service` | 音乐播放器 |
| `dlna_serv.service` | DLNA 服务 |
| `player_serv.service` | 播放器服务 |
| `thumb_serv.service` | 缩略图生成 |
| `thumb_core.service` | 缩略图核心处理 |
| `comic_serv.service` | 漫画阅读 |

### 11.4 相册与 AI
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `photo_serv.service` | 相册服务 |
| `ai_serv.service` | AI 总服务 |
| `aiconsole_serv.service` | AI 控制台 |
| `ai_mcp_serv` | AI MCP 服务 |
| `itm_image_ai_sdk_server` | 图像 AI（人物/场景/物体识别） |
| `itm_text_ai_sdk_server` | 文字 AI（OCR/文字识别） |
| `ocr_ai_sdk_server` | OCR 服务 |
| `pet_ai_sdk_server` | 宠物识别 |
| `scene_ai_sdk_tool` | 场景识别 |
| `save_head_ai_sdk_server` | 头像保存识别 |
| `nlp_ai_sdk_server` | NLP 自然语言处理 |
| `nlplabel_ai_sdk_server` | NLP 标签 |
| `llama_serv_gpu@.service` | LLM GPU 推理 |
| `llama_serv_sycl@.service` | LLM SYCL 推理 |
| `ugreen_rag_serv@.service` | RAG 检索增强 |
| `vs_db_cluster_ai_sdk_tool` | 向量数据库聚类 |

### 11.5 备份与同步
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `syncbackup_serv.service` | 同步与备份 |
| `webdav.service` | WebDAV 服务 |
| `rsync.service` | Rsync 服务 |

### 11.6 下载与 Docker
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `docker_serv.service` | Docker 管理服务 |
| `docker.service` | Docker 守护进程 |
| `download_serv.service` | 下载中心 |
| `xunlei_serv.service` | 迅雷下载 |

### 11.7 安全与监控
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `antivirus_serv.service` | 安全管家（病毒查杀） |
| `log_serv.service` | 日志中心 |
| `taskmgr_serv.service` | 任务管理器 |

### 11.8 搜索与索引
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `search_serv.service` | 全局搜索 |
| `index_serv.service` | 索引服务 |

### 11.9 辅助应用
| systemd 服务名 | 对应功能 |
|---------------|---------|
| `app_serv.service` | 应用中心 |
| `office_serv.service` | 在线文档 |
| `editor_serv.service` | 文本编辑器 |
| `note_serv.service` | 笔记/在线文档 |
| `version_serv.service` | 版本资源管理器 |
| `help_serv.service` | 帮助中心 |
| `kvm_serv.service` | 虚拟机 |
| `miniscreen_serv.service` | 小屏幕显示 |
| `hdmi-action.service` | HDMI 输出 |
| `ugminidlna.service` | MiniDLNA 服务 |

### 11.10 系统支撑服务
| systemd 服务名 | 功能 |
|---------------|------|
| `ugreen-psql.service` | PostgreSQL 数据库 |
| `redis.service` / `redis-server.service` | Redis 缓存 |
| `dnsmasq.service` | DNS/DHCP |
| `smb.service` / `smbd.service` / `nmbd.service` | Samba 文件共享 |
| `jobmgr_serv.service` | 定时任务管理器 |
| `discovery_serv.service` | 服务发现 |
| `domain_tool.service` | 域名工具 |
| `netevent.service` | 网络事件 |
| `conf_tool` | 配置工具 |
| `certgen` / `ugcert-generator` | 证书生成 |
| `ugp2pserver` | P2P 穿透 |
| `ug-reporter` | 遥测上报 |
| `ugupdate` | 系统更新 |
| `ugnginx-reload` | Nginx 热加载 |
| `ugtoken-clear` | Token 清理 |
| `ugininstall` / `ugpostinst` / `ugprerm` | 安装/卸载脚本 |
| `ugziper` | 压缩解压 |
| `smartmontools.service` | 硬盘 SMART 监控 |
| `hwmonitor.service` | 硬件监控 |
| `earlyoom.service` | 内存不足保护 |
| `factory-reset.target` | 恢复出厂 target |

---

## 十二、日志文件速查

### 12.1 UGREEN 应用日志路径
> 所有 UGREEN 服务日志集中在 `/var/ugreen/log/`

| 日志文件模式 | 对应服务 | 常用排查场景 |
|-------------|---------|-------------|
| `cloud_serv.slog` | UGREENlink 云连接 | 外网连接失败、设备离线 |
| `gateway_serv.slog` | 网关 | 登录异常、反向代理 |
| `ctl_serv.slog` | 控制面板 | 设置不生效 |
| `filemgr_serv.slog` | 文件管理器 | 文件操作失败 |
| `filemgr_serv_fileOperations.slog` | 文件操作详情 | 复制/移动/删除异常 |
| `storage_serv.slog` | 存储管理器 | 存储池创建失败、RAID异常 |
| `video_serv.slog` | 影视中心 | 刮削失败、播放异常 |
| `media_serv*.log` | 媒体处理 | 转码调度、元数据 |
| `transcode_serv*.log` | 转码服务 | 转码失败 |
| `photo_serv.slog` | 相册 | AI识别失败、相册打不开 |
| `music_serv.slog` | 音乐 | 播放问题 |
| `syncbackup_serv.slog` | 同步与备份 | 备份失败、同步中断 |
| `download_serv.slog` | 下载中心 | 下载失败、PT问题 |
| `docker_serv.slog` | Docker管理 | 容器异常 |
| `kvm_serv.slog` | 虚拟机 | 虚拟机启动失败 |
| `antivirus_serv.slog` | 安全管家 | 病毒查杀异常 |
| `index_serv.slog` | 索引 | 搜索不到文件 |
| `search_serv*.slog` | 全局搜索 | 搜索性能问题 |
| `ugos_serv.slog` | UGOS 核心 | 系统级异常 |
| `app_serv.slog` | 应用中心 | 安装/更新失败 |
| `taskmgr_serv.slog` | 任务管理器 | 任务调度异常 |
| `webdav.log` | WebDAV | WebDAV 连接 |
| `xunlei_serv.slog` | 迅雷 | 迅雷无法连接 |
| `ai_serv.slog` | AI服务 | AI功能异常 |
| `gldev.log` | GPU/显卡 | 硬件加速问题 |
| `nginx/` | Nginx 日志目录 | 访问日志、错误日志 |

**日志级别**：
- `*.slog` — 结构化日志（UGREEN 自定义格式）
- `*_panic` — 崩溃日志（最重要，出现即异常）
- `*.log` — 纯文本日志
- `*.slog.N` / `*.slog.N.gz` — 历史滚动日志

### 12.2 系统日志
- `/var/log/syslog` — 系统日志
- `/var/log/nginx/` — Nginx 日志
- `/var/log/samba/` — Samba 日志
- `/var/log/postgresql/` — PostgreSQL 日志
- `/var/log/redis/` — Redis 日志
- `/var/log/ugreen-psql/` — UGREEN PostgreSQL
- `/var/log/ugnas-doctor/` — NAS 诊断日志

---

## 十三、Docker 配置

```json
// /etc/docker/daemon.json
{
    "data-root": "/volume1/@docker",
    "registry-mirrors": ["https://docker.1ms.run"]
}
```

- Docker 数据存储在存储池上（`/volume*/@docker/`）
- 镜像加速使用 `docker.1ms.run`

---

## 十四、网络架构

```
外网用户 → UGREENlink Cloud → [P2P穿透/中继] → NAS (ugp2pserver)
                              ↓
内网用户 → nginx (反代) → gateway_serv → 各业务服务
```

- **nginx**：反向代理总入口
- **cloud_serv**：与 UGREENlink 云服务通信，维护长连接
- **ugp2pserver**：P2P 穿透服务
- **gateway_serv**：内部网关，路由请求到各微服务

---

## 十五、服务配置与系统配置详解

### 15.1 /service_option.json — 服务选项配置

位于根目录，为型号特定的服务参数覆盖：

```json
[
  {
    "Model": ["iDX6011", "iDX6011 Pro"],
    "Option": [
      {"Key": "Service.CPUQuota", "Value": ""},
      {"Key": "Service.MemoryMax", "Value": ""}
    ]
  }
]
```

- 按型号(`Model`)分组，支持多型号共用配置
- 可配置 `CPUQuota`（CPU 配额）和 `MemoryMax`（内存上限）

### 15.2 /runtime/ 目录

- 空目录，属于 overlay 文件系统
- `df -h /runtime` 显示为 overlay 分区（系统盘 overlay 层）
- 可能用于运行时临时数据，当前版本为空

### 15.3 Nginx 反向代理配置

**站点配置**：`/etc/nginx/sites-enabled/default`

**主配置 `/etc/nginx/nginx.conf` 关键特性**：
- `user root root` — 以 root 运行
- `worker_processes auto` — 自动匹配 CPU 核心数
- **Lua 支持**：`init_by_lua_block { require "biz_detector" }`，Lua 路径 `/etc/nginx/lua/`
- **TLS**：include `/etc/nginx/ugreen_tls.conf`，SSL 会话缓存 10MB，超时 1h
- **Gzip**：压缩等级 6，排除 `application/octet-stream`（保证下载进度）
- **日志格式**：自定义 `custom_format`，包含 upstream 连接/响应时间
- **upstream 定义**：`/etc/nginx/http.d/*.stream`
- **server 块**：`/etc/nginx/server.d/*.conf`
- 配置文件链：`ugreen_redirect.conf` → `ugreen_ssl_redirect.conf` → `ugreen.conf` → `ugreen_ssl.conf` → `ugreen_ssl2.conf` → `ugreen_ssl_internal.conf`

### 15.4 /ugreen/.config/ 配置目录

| 文件/目录 | 用途 |
|----------|------|
| `access.conf` | 访问控制配置 |
| `collect.json` | 数据采集/遥测配置 |
| `app_eula.json` | 应用最终用户协议 |
| `appstore.json` | 应用商店配置 |
| `app_suggest.json` | 应用推荐配置 |
| `block_ip_list` | IP 黑名单 |
| `connections` | 连接管理 |
| `domain_white_list` | 域名白名单 |
| `faillock.conf` | 登录失败锁定配置 |
| `faillock_white.json` | 登录失败锁定白名单 |
| `FileManager` | 文件管理器配置目录 |
| `firewall.d/` | 防火墙规则目录 |
| `groupid.incr` | 用户组 ID 自增计数器 |
| `userid.incr` | 用户 ID 自增计数器 |
| `kvm.conf` | 虚拟机配置 |
| `local_white_list` | 本地白名单 |
| `passwd.config` | 密码配置 |
| `password-policy.json` | 密码策略（复杂度要求等） |
| `power.build` | 电源管理配置 |
| `security.ini` | 安全配置 |
| `ssl/` | SSL 证书目录 |
| `system.json` | 系统级配置 |
| `taskMgrServiceCache` | 任务管理器服务缓存 |
| `taskMgrServiceSubscribe` | 任务管理器服务订阅 |
| `thumb_conf.json` | 缩略图配置 |
| `white_ip_list` | IP 白名单 |

### 15.5 /ugreen/data/ 数据目录

| 文件 | 用途 |
|------|------|
| `compatibility.json` | 兼容性数据 |
| `desktop_components.json` | 桌面组件布局 |
| `new_components` | 新增组件配置 |
| `user_components` | 用户自定义组件 |

### 15.6 /ugreen/project.json — 项目配置

```json
{
  "i18n_files": [
    {"name": "ugnas.ugreen",      "type": "internal", "path": "language/ugreen.csv"},
    {"name": "ugnas.ugtask",      "type": "internal", "path": "language/ugtask.csv"},
    {"name": "ugnas.msgcli",      "type": "internal", "path": "language/msgcli.csv"},
    {"name": "ugnas.errno",       "type": "internal", "path": "language/errno.csv"},
    {"name": "ugnas.timezone",    "type": "internal", "path": "language/timezone.csv"},
    {"name": "ugnas.firewall_geoip", "type": "internal", "path": "language/firewall_geoip.csv"}
  ],
  "info": {"is_beta": true}
}
```

- 6 个国际化翻译文件（UI、任务、消息客户端、错误码、时区、防火墙地理IP）
- `is_beta: true` — 当前为 Beta 版本标识

---
## 十六、常用诊断命令参考

```bash
# ======== 存储 ========
df -h                                    # 查看挂载与空间
lsblk                                    # 磁盘布局
btrfs filesystem df /volume1             # Btrfs 空间详情
btrfs scrub status /volume1              # Btrfs 数据校验状态
cat /proc/mdstat                          # RAID 状态
mdadm --detail /dev/md1                   # RAID 详情

# ======== Docker ========
cat /etc/docker/daemon.json              # Docker 配置
ls /volume*/@docker/                     # Docker 数据目录
docker info                               # Docker 引擎信息

# ======== 数据库 ========
# 影视数据库
PGPASSWORD="G-2WSX6YJM-$(cat /tmp/factory/sn.txt)" psql -h 127.0.0.1 -p 5433 -U postgres -d video

# 相册数据库
psql -p5434 -d photo -Upostgres         # 进入后 \c photo2 切到2.0库

# ======== 日志 ========
# 服务日志（最重要）
ls -la /var/ugreen/log/
cat /var/ugreen/log/<服务名>_panic       # 崩溃日志
tail -f /var/ugreen/log/cloud_serv.slog  # 实时跟踪云连接

# 系统日志
journalctl -u <service_name> -n 100 --no-pager
journalctl -u cloud_serv -f              # 实时跟踪

# ======== 服务管理 ========
systemctl list-units --state=failed      # 失败服务
systemctl status cloud_serv             # 服务状态
systemctl restart cloud_serv            # 重启服务

# ======== SN 序列号 ========
cat /tmp/factory/sn.txt                  # 序列号（数据库密码依赖此值）
cat /mnt/factory/sn.txt                  # 出厂配置中的序列号

# ======== 升级/安装 ========
cat /var/log/ugreen-upgrade.txt          # 升级日志
cat /var/ugreen/log/ugininstall.slog     # 安装日志

# ======== 密钥 ========
# 影视数据库密码 = G-2WSX6YJM-<SN>
echo "G-2WSX6YJM-$(cat /tmp/factory/sn.txt)"
```

---

## 十七、文件格式支持总览

> 来源：绿联云知识中心「格式支持」分类 (https://support.ugnas.com/knowledgecenter/#/detail/eyJjb2RlIjoiMiYmNTU1In0=)
> 更新时间：2025-12-10

### 17.1 相册 — 支持上传的图片和视频格式

**RAW 格式（主流相机）**：
`RAW, CR2, CR3, NEF, ARW, RAF, RW2, PEF, DNG, 3FR, ORF, ICO, PSD`

**图片格式**：
`JPG, JPEG, PNG, GIF, BMP, WEBP, HEIC, HEIF`

**视频格式**：
`MP4, MOV, WMV, FLV, AVI, AVCHD, WebM, MKV, ASF, MPG, RM, RMVB`

**注意事项**：
- Live Photo 由静态照片和视频组成，两者都必须存在才能播放
- iOS 通过照片请求链接上传时，HEIC 文件会自动转换为 JPEG
- 暂不支持 360 度照片和视频

#### Live Photo 合成配对机制（2026-12-11 沉淀）

**配对靠元数据 UUID，不是文件名。** 一张实况图 = 主图（HEIC/JPG）+ 同名 MOV，两端各自写入同一个 `ContentIdentifier`（UUID），相册靠这个 UUID 一致才配成一对：
- 图片端：Apple MakerNote tag 17 `ContentIdentifier`（0x0011），以扩展属性形式出现时叫 `MediaGroupUUID`
- 视频端：QuickTime metadata atom `com.apple.quicktime.content.identifier`
- 另有 `com.apple.quicktime.still-image-time` 标记静帧在视频中的位置
- 缺任一 UUID、或两端 UUID 不一致 → iOS/相册不会配对，退化为普通照片+视频

**绿联相册实际行为（NAS 社区官方 2026-10-19 回复）**：
- iOS 直传 / 相册备份上来的实况资源：通过 UUID 匹配后合并展示
- 非直传（网盘下载、微信/第三方转存）：根据厂商 + 文件名主动关联
- 资源信息（元数据）有差异：拆成图片 + 视频分别展示
- 「合并成单一 .livp 文件」是待产品评估的新需求，当前不支持

**客户高频误区**：以为把照片和 MOV 改成同名同前缀就能合成 —— 改名没用，配对键是 UUID。经网盘/微信转存常会抹掉 `ContentIdentifier`，导致改完名仍合成不了。

**检查命令**（判断为何合成不了）：
```bash
# 图片端 ContentIdentifier
exiftool -G1 -a -s IMG_XXXX.HEIC | grep -iE 'contentidentifier|mediagroupuuid|stillimage'
# 视频端 ContentIdentifier
exiftool -G1 -a -s IMG_XXXX.MOV | grep -iE 'contentidentifier|still.image.time'
# 两端 UUID 一致才会被配对；缺失或不一致即原因
# 视频端无 exiftool 时可用 ffprobe
ffprobe -v quiet -print_format json -show_format IMG_XXXX.MOV | grep -i identifier
```
UGOS Pro 无 exiftool 时：`apt-get install -y libimage-exiftool-perl`。诊断包场景可 grep `appLog/photo_serv.slog` 的 `isLivePhoto` 字段确认相册是否识别为实况。

### 17.2 相册 — AI 识别支持的图像格式

**常见格式**：`JPG, JPEG, PNG, GIF, BMP, WEBP, HEIC, HEIF`

**RAW 格式**：`3FR, ARW, CR2, CR3, DNG, NEF, ORF, PEF, RAF, RW2`

注意：目前暂不支持视频格式的 AI 识别。

### 17.3 音乐 — 支持的音频格式

| 平台 | 支持的音频格式 |
|------|---------------|
| **PC 端** (Windows/macOS) / **Web 浏览器** | `.aac` `.mp3` `.wav` `.ogg` `.flac` `.wma` `.dff` `.dsf` `.alac` `.aiff` `.ape` `.m4a` |
| **移动端** (iOS/Android) | `.aac` `.aif` `.aiff` `.ape` `.au` `.flac` `.mp3` `.wav` `.ra` `.dts` `.wma` `.ac3` `.amr` `.m4r` `.mka` `.alac` `.m4a` `.ogg` |

**歌词格式**：`.lrc`（标准歌词文件格式，支持时间轴同步），外挂歌词需与音频文件同名同目录。

**建议**：优先使用 `.mp3`, `.flac`, `.m4a` 等通用格式确保跨平台兼容；无损需求推荐 `.flac`, `.alac`, `.ape`, `.dsf`。

### 17.4 影视中心 — 支持的视频格式

> 来源：绿联云知识中心「影视中心播放器支持的视频格式」文章 (articleInfoId=643)
> 更新时间：2025-12-10

#### 支持入库与播放的视频格式

| 视频格式 | 格式说明 | 入库与播放状态 |
|---------|---------|:---:|
| **mkv, mp4, mov, avi** | 主流封装格式 | 支持 |
| **rm, rmvb, flv, webm, 3gp** | 流媒体与网络视频格式 | 支持 |
| **m4v, mpeg, mpg, wmv, vob** | 常见媒体格式 | 支持 |
| **ts, m2ts** | 高清传输流格式 | 支持 |
| **iso** | 光盘镜像文件 | 支持 |

> 部分机型支持 STRM 文件格式（UGOS Pro 系统更新后新增）
> 播放能力：4K 原盘 (BDMV/ISO)、杜比视界、HDR、蓝光、4K，支持外挂字幕

#### 特殊格式 (ISO / BDMV) 入库规则

- **单文件 ISO**：直接扫描入库并播放
- **多文件 ISO（分卷）**：若一部影片被切割成多个 ISO 文件，系统识别为同一影片下的多个版本
- **BDMV 文件夹**：目录内包含多个 `m2ts`/`ts` 视频流文件，系统识别为该影片的多个版本

#### 多版本切换操作

当同一影片存在多个版本（如 1080P/4K/DV/HDR），或因分卷 ISO/BDMV 被识别为多文件时：

**PC/Web 端**：
1. 影视中心 → 目标影片详情页
2. 右侧操作栏 → 单击 **"···"** → 选择 **"切换版本"**
3. 从版本列表中选择需要的视频版本

**移动端**：
1. 绿联云 APP 影视中心 → 目标影片详情页
2. 屏幕右上角 **"···"** → 底部菜单 → **"切换版本"**
3. 版本明细列表中选取目标版本

### 17.5 文件管理器 — 支持的压缩格式

`zip, 7z, tar, gz, tgz, rar, iso`

## UGOS Pro 时间校准机制（实机确认 2026-09-04, DXP4800PRO）
- 校时程序：systemd-timesyncd（Debian 12 自带 SNTP 客户端），systemd+ 用户运行，NTP service: active
- 配置：/etc/systemd/timesyncd.conf，NTP=pool.ntp.org（UI 控制面板"时间→自动与时间服务器同步"对应此项）；PollIntervalMinSec=32 / MaxSec=2048 均为默认注释值
- 同步节奏：指数退避 32s 起步翻倍，时钟稳定后固定在最大 2048s ≈ 34min8s 一次
- 状态查看：timedatectl timesync-status（Server/Poll interval/Offset/Jitter）；journalctl -u systemd-timesyncd 可能无日志输出，属正常，不影响判断
- 与 LED 亮度工单（TAPD 1140685585001192688）关联：NAS 侧校时正常（offset 仅 ms 级），该工单根因在界面显示取浏览器时间而非设备时区时间，与 NAS 校时频率无关

## btrfs 报 wr/rd errs 的排查要点（2026-09-04 沉淀）
- 日志形态：`BTRFS error (device dm-0 state EA): bdev /dev/mapper/ug_<SN>_<ts>_pool1-volume1 errs: wr N, rd N, flush 0, corrupt 0, gen 0`，常伴 `error loading props for ino NNN (root 257): -5`、`checksum verify failed ... level 0`
- 判读关键：
  - `corrupt 0` + `wr/rd > 0` = 块设备层 I/O 失败（写入被下层拒绝/读不出来），不是校验层判坏
  - 与 `level verify failed on logical X mirror 1/2` 区分：后者是元数据树写坏、scrub 无好副本可救
  - `-5` = EIO，是读 inode props 时下层返回 I/O 失败的连带反应，不是 inode 本身损坏
- 头号嫌疑（UGOS 架构特有）：卷名含 `pool1` = LVM thin pool。**thin pool data% 写满会导致所有写入返回 EIO** → 直接触发 btrfs wr errs。必须先跑 `lvs -a -o name,lv_size,data_percent,metadata_percent,pool_lv`，再看 SMART/RAID，顺序不能反
- 无备份客户的数据抢救顺序（禁止先 --repair）：
  1. 只读定性：btrfs device stats / btrfs filesystem show / lvs -a / cat /proc/mdstat / smartctl -H -A
  2. 抢救：目标盘挂到 /mnt/rescue → `btrfs restore -ivx /dev/mapper/<lv> /mnt/rescue/restore`（源卷最好卸载；-i 遇错继续、-v 进度、-x 带扩展属性）；元数据烂到 restore 读不出树时改用 `mount -o ro,rescue=all,skip_balance` 再 rsync
  3. 数据落地后再谈修复：thin pool 满→扩容；盘坏→换盘重建；仅少量树损→评估 btrfs check --repair

## 配置备份还原：文件名校验不一致（2026-12-16）
- 官方文档（support.ugnas.com/article/110、ugnas.com/tutorial-detail/id-170）只要求本地配置文件为 `.ugb`，**未要求文件名包含 `backup_restore`**。
- 历史版本本地备份下载文件名固定为 `backup_restore.ugb`；较新固件（1.22.x 实测）本地备份命名改为 `nasync_<版本后4位>_<时间戳>.ugb`，如 `nasync_0022_20261216104751.ugb`。
- 换新设备导入时报 `文件名需包含backup_restore`，是**新设备当前下发的还原页前端仍沿用旧文件名白名单**（`file.name.includes('backup_restore')`），与 .ugb 内容有效性无关。桌面端/网页端前端资源由 NAS 下发，所以“换设备/换版本”会换校验规则，不是 PC 本地缓存问题。
- 处置：先把文件名改成包含 `backup_restore`（如 `backup_restore_nasync_0022_20261216104751.ugb`）再导入；若进入“备份信息”页则文件有效。若改名后仍不通过，再把新设备固件升级到与源设备一致或更高版本后重试。
- 对客户话术：这是不同版本界面校验规则没同步，备份文件本身正常，改名即可继续还原，不涉及数据丢失。
