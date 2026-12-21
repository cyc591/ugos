# network 产品参考（protobuf 通道）

NAS 网络配置查询命令组：网关、DNS、代理等常规配置，以及各网卡的连接状态与 IP 配置。
走 protobuf 开放 CLI 通道（`/ugreen/opencli/v1/ugreen.ctlserv.internal.grpc/ctlserv.Network/{method}`），请求与响应都是 pb 编码。

两个方法由控制面板的 `ctlserv.Network` 转发给网络服务，走控制面板的 socket；访问令牌需要授予声明
`/ctlserv.Network/GetGeneralConfig`、`/ctlserv.Network/GetIfaceList` 的权限节点。
控制面板 1.20.0.0153（UGOS 1.20.0.0113）上两个方法都已实测可用；1.20.0.0151 上报「该方法在当前 NAS 上不可用」
（`compat_method_not_provided`），说明控制面板还没开放它们。控制面板随固件更新，告诉用户在「控制面板 → 系统更新」
升级固件后再试，不要反复重试。

## 命令索引

| 命令 | pb_method | 说明 |
|------|-----------|------|
| [`network general`](#network-general) | `GetGeneralConfig` | 默认网关、DNS、多网关、IP 冲突检测、代理 |
| [`network iface ls [IFACE]`](#network-iface-ls) | `GetIfaceList` | 各网卡：类型、启用、链路、速率、MTU、MAC、IPv4 / IPv6 |

**全部是只读查询。** 修改 IP、DNS、网关、代理、Bond、MTU 等 CLI 一律做不到（改错会让 NAS 失联），
请用户去 NAS「控制面板 → 网络」操作。

## Agent 规范

1. 始终加 `--format json`；给人看时才用 `--format table`
2. 问「NAS 的 IP 是多少 / 网线插好没有 / 网速多少」用 `iface ls`；问「DNS / 网关 / 代理」用 `general`
3. **有没有拿到地址看 `ipv4.ip_addr` 是否为空，不要看 `ipv4.status`**：真机上已连通、已有地址的网卡
   `ipv4.status` 也是 `IP_STATUS_ENABLED`
4. 代理密码恒为 `***`，没有办法取到原值

## network general

```bash
unc network general --format json
unc network general --format table
```

`data`：

| 字段 | 说明 |
|------|------|
| `general.ipv4_gateway` / `ipv6_gateway` | `{iface_label, iface_name, ipaddr}`：默认网关所在网卡与网关地址；未配置时三个字段都是空串 |
| `general.dns_mode` | `DNS_ADDRESS_MODE_AUTO`（跟随 DHCP）/ `DNS_ADDRESS_MODE_MANUAL` |
| `general.dns_servers[]` | 手动 DNS，**只在 `MANUAL` 时生效**；与网卡的 `ipv4.dns_servers` 是两份列表，可以不同，用户问 DNS 时两处都报 |
| `general.multiple_gateways_enabled` / `ip_conflict_check_enabled` | 多网关、IP 冲突检测 |
| `proxy.proxy_enabled` | 是否启用代理 |
| `proxy.proxy_servers[]` | `{host, port, protocol}`；没配代理时可能有一条全空的记录，不代表有代理 |
| `proxy.auth` | `{auth_enabled, username, password: "***"}` |

## network iface ls

```bash
unc network iface ls --format table
unc network iface ls --format json
unc network iface ls eth0 --format json      # 只查一块网卡（区分大小写）
```

网卡名不存在时**不报错**，`data.ifaces` 是空数组——先不带参数列一遍确认网卡名。

`data.ifaces[]`：

| 字段 | 说明 |
|------|------|
| `interface` / `label` | 内核网卡名（`eth0`、`bond0`）/ 界面显示名（`LAN1`） |
| `type` | `INTERFACE_TYPE_ETHERNET` / `BOND` / `WIFI` / `PPPD` / `VPN` / `BR` / `VBR` / `VR` / `VLAN` / `THUNDERBOLT` / `UNKNOWN` |
| `status` | `ENABLE_STATUS_ENABLED` / `ENABLE_STATUS_DISABLED` |
| `connection` | `CONNECT_STATUS_CONNECTED` / `CONNECT_STATUS_DISCONNECTED`（网线没插或链路断） |
| `speed` | 协商速率，Mbps；`-1`（或 0）表示没有链路、读不到 |
| `mtu`、`mac` | MTU 字节、MAC 地址 |
| `ipv4` / `ipv6` | `{status, ip_addr, ipv6_addrs[], prefix_len, netmask, gateway, dns_servers[], is_default_route, protocol}` |
| `bond_mode`、`slaves[]` | **只对 Bond（slaves 还有 Bridge）有意义**；普通网卡上是 `BOND_MODE_UNKNOWN` 与空数组 |

- `ipv4.protocol`：`IP_PROTOCOL_DHCP` 自动获取 / `IP_PROTOCOL_STATIC` 静态 / `IP_PROTOCOL_NONE` 未配置
- `ipv4.status` 与 IDL 描述对不上（见 Agent 规范第 3 条），不要用它判断是否连通；`ipv6.ipv6_addrs` 里的地址带前缀长度（`fe80::…/64`）
- 默认网关所在网卡以 `network general` 的 `ipv4_gateway.iface_name` 为准，`is_default_route` 在真机上不可靠

## 错误处理

| 报错 | 含义 | 该怎么做 |
|------|------|----------|
| `PermissionDenied`（访问令牌未授权该方法） | 令牌没有该方法的权限节点 | 把报错里的方法名转告用户，请他在 NAS 上新建一个授予了对应权限节点的访问令牌后重新连接（令牌创建后权限不可修改）；不要换命令绕过 |
| 「…在当前 NAS 上不可用：未安装、已安装但未运行、版本过旧…」 | 控制面板没有运行、版本过旧或开放 CLI 权限没注册成功 | 请用户在应用中心确认控制面板在运行并检查更新，不要重试 |
| 「该方法在当前 NAS 上不可用」 | 控制面板版本较旧（如 1.20.0.0151），还没开放这两个方法 | 停止重试，请用户升级固件（控制面板随固件更新，1.20.0.0153 上已实测可用） |
