"""
SSH 连接模块
============
职责：用 paramiko 登录 NAS，自动 sudo 提权执行只读诊断脚本，返回结果文本。

设计要点：
- 用 NAS 管理员账号登录（与客户日常 sudo -i 提权的用法一致）
- 自动探测 sudo 是否免密；需要密码时把密码随脚本一起从 stdin 喂入
- 连接复用：连一次，多个诊断共用同一连接
- 超时保护：连接 10 秒，命令 90 秒，避免界面卡死
- 只读约束：只允许执行本工具内置的诊断脚本，不接受任意命令
- 密码只存内存，不落盘；退出即清除
"""

import os

import paramiko


class SSHClient:
    def __init__(self):
        self.client = None
        self.info = {}          # 当前连接信息，仅内存
        self.password = None    # 管理员密码，仅内存，用于 sudo 提权
        self.sudo_need_pw = None  # None=未探测, True=sudo 需密码, False=免密

    def connect(self, host: str, port: int, user: str, password: str) -> dict:
        """建立 SSH 连接，并探测 sudo 提权方式。"""
        self.close()
        try:
            c = paramiko.SSHClient()
            c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            c.connect(
                hostname=host.strip(),
                port=int(port),
                username=user.strip(),
                password=password,
                timeout=10,
                allow_agent=False,
                look_for_keys=False,
            )
            self.client = c
            self.password = password
            self.info = {"host": host, "port": port, "user": user}

            # 探测 sudo：先试免密，不行则用密码验证（确认管理员密码就是 sudo 密码）
            probe = self.run("sudo -n true 2>/dev/null", timeout=10)
            if probe.get("code") == 0:
                self.sudo_need_pw = False
            else:
                self.sudo_need_pw = True
                # 用密码验证 sudo，密码错就直接报错，避免后续检测全乱
                chk = self._run_with_password("true", timeout=10)
                if chk.get("code") != 0:
                    return {"ok": False, "error": "sudo 提权失败：管理员密码不正确，或该账号无 sudo 权限"}

            # 取系统信息，验证连接可用（普通账号即可读，不需要 sudo）
            out = self.run("cat /etc/os-release 2>/dev/null | head -3; uname -a")
            return {
                "ok": True,
                "host": host,
                "user": user,
                "sudo_mode": ("需密码" if self.sudo_need_pw else "免密"),
                "sysinfo": out.get("stdout", "").strip(),
            }
        except paramiko.AuthenticationException:
            return {"ok": False, "error": "账号或密码错误"}
        except paramiko.SSHException as e:
            return {"ok": False, "error": f"SSH 连接失败：{e}"}
        except Exception as e:
            msg = str(e)
            if "timed out" in msg.lower():
                return {"ok": False, "error": "连接超时：请确认 IP/端口正确、NAS 已开启 SSH"}
            if "refused" in msg.lower():
                return {"ok": False, "error": "连接被拒绝：该端口没有服务监听，请确认端口映射"}
            return {"ok": False, "error": f"连接失败：{msg}"}

    def run(self, command: str, timeout: int = 60) -> dict:
        """
        执行一条普通命令，返回 {'stdout': str, 'stderr': str, 'code': int}。
        只被本工具内部调用（探测 sudo、读系统信息）。
        """
        if not self.client:
            return {"stdout": "", "stderr": "未连接", "code": -1}
        try:
            stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
            out = stdout.read().decode("utf-8", errors="replace")
            err = stderr.read().decode("utf-8", errors="replace")
            code = stdout.channel.recv_exit_status()
            return {"stdout": out, "stderr": err, "code": code}
        except Exception as e:
            return {"stdout": "", "stderr": str(e), "code": -1}

    def _run_with_password(self, command: str, timeout: int = 15) -> dict:
        """用 sudo -S + 密码执行一条简单命令（仅用于连接时验证 sudo 密码）"""
        if not self.client:
            return {"stdout": "", "stderr": "未连接", "code": -1}
        try:
            stdin, stdout, stderr = self.client.exec_command(
                "sudo -S -p '' " + command, timeout=timeout
            )
            stdin.write((self.password or "") + "\n")
            stdin.flush()
            stdin.channel.shutdown_write()
            out = stdout.read().decode("utf-8", errors="replace")
            err = stderr.read().decode("utf-8", errors="replace")
            code = stdout.channel.recv_exit_status()
            return {"stdout": out, "stderr": err, "code": code}
        except Exception as e:
            return {"stdout": "", "stderr": str(e), "code": -1}

    def run_script(self, script_path: str, timeout: int = 90) -> dict:
        """
        执行"本地" shell 脚本：读取脚本内容，通过 stdin 传给远程 bash，自动 sudo 提权。

        关键点：
        - 免密 sudo：直接 `sudo -n bash -s`，stdin 全是脚本
        - 需密码 sudo：`sudo -S -p '' bash -s`，stdin 第一行为密码，其后为脚本
          sudo 读走第一行密码后，剩余 stdin 正好被 bash -s 当作脚本读取，两者不冲突
        - 脚本不落盘 NAS，改本地脚本立即生效
        """
        if not self.client:
            return {"stdout": "", "stderr": "未连接", "code": -1}
        try:
            with open(script_path, "r", encoding="utf-8") as f:
                script = f.read()

            # 注入「进程名 -> 中文服务名」映射：一处维护，所有诊断脚本共用。
            # 只在内存里拼接到脚本前面，不在 NAS 落盘；catch_wakeup 的 watcher
            # 由 heredoc 生成，注入内容会随 heredoc 一起写进 /tmp 的 watcher。
            map_path = os.path.join(os.path.dirname(script_path), "svc_names.sh")
            if os.path.exists(map_path):
                with open(map_path, "r", encoding="utf-8") as f:
                    svc = f.read()
                # 外层脚本直接用；catch_wakeup 的 watcher 由 heredoc 生成，
                # 靠占位符把函数写进 watcher 文件（它是独立 bash 进程，继承不到外层函数）
                script = script.replace("__SVC_NAMES__", svc)
                script = svc + "\n" + script

            if self.sudo_need_pw:
                command = "sudo -S -p '' bash -s"
                payload = (self.password or "") + "\n" + script
            else:
                command = "sudo -n bash -s"
                payload = script

            stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
            stdin.write(payload)
            stdin.flush()
            stdin.channel.shutdown_write()  # 关闭写端，让 bash 开始执行
            out = stdout.read().decode("utf-8", errors="replace")
            err = stderr.read().decode("utf-8", errors="replace")
            code = stdout.channel.recv_exit_status()
            return {"stdout": out, "stderr": err, "code": code}
        except Exception as e:
            return {"stdout": "", "stderr": str(e), "code": -1}

    def is_connected(self) -> bool:
        if not self.client:
            return False
        transport = self.client.get_transport()
        return transport is not None and transport.is_active()

    def close(self):
        if self.client:
            try:
                self.client.close()
            except Exception:
                pass
            self.client = None
        self.info = {}
        self.password = None
        self.sudo_need_pw = None
