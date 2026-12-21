#!/usr/bin/env python3
"""
UGOS Pro NAS 异常关机日志自动分析器（改进版）

用法：
    python generate_report.py <输入路径> [输出HTML路径]

输入路径可以是：
  - .tgz 诊断包        → 自动解压并找到 journal-5days.log（推荐）
  - journal-5days.log  → 直接分析
  - 日志所在目录        → 自动查找 journal-5days.log

如同时存在 kern.log / sysinfo.json，自动一并分析。输出结构化 HTML 报告。
"""

import re
import sys
import os
import tarfile
import tempfile
import shutil
import json
from datetime import datetime
from pathlib import Path


# ── 搜索模式定义 ──────────────────────────────────────────────

PATTERNS = {
    "kernel_boot": {
        "regex": r"(-- Boot [a-f0-9]+|Booting Linux on physical CPU|Linux version)",
        "label": "内核启动",
        "category": "系统",
    },
    "docker_shutdown": {
        "regex": r"Daemon shutdown complete",
        "label": "Docker 正常停止",
        "category": "服务",
    },
    "postgres_shutdown": {
        "regex": r"received smart shutdown request",
        "label": "PostgreSQL 收到停止信号",
        "category": "服务",
    },
    "system_shutdown_log": {
        "regex": r"insertLog control_panel System shutdown",
        "label": "系统记录关机事件",
        "category": "系统",
    },
    "system_shutdown": {
        "regex": r"systemd\[1\].*(Shutting down|System is powering down|System is rebooting|Reached target Shutdown|Finished systemd-(poweroff|reboot|halt)|Stopped .* System (poweroff|halt|reboot))",
        "label": "systemd 系统级关机流程",
        "category": "系统",
    },
    "abnormal_shutdown_notify": {
        "regex": r"abnormal_shutdown",
        "label": "异常关机通知触发",
        "category": "通知",
    },
    "last_safe_shutdown_missing": {
        "regex": r"last__safe_shutdown.*no such file",
        "label": "标志文件缺失",
        "category": "标志文件",
    },
    "last_safe_shutdown": {
        "regex": r"NormalFlag|GetLastShutdownTime",
        "label": "标志文件检查",
        "category": "标志文件",
    },
    "kernel_panic": {
        "regex": r"Kernel panic",
        "label": "内核 Panic",
        "category": "内核",
    },
    "kernel_oops": {
        "regex": r"Oops(?: -|:)",
        "label": "内核 Oops",
        "category": "内核",
    },
    "kernel_call_trace": {
        "regex": r"Call trace:",
        "label": "内核调用栈",
        "category": "内核",
    },
    "ups_battery": {
        "regex": r"(on battery|power failure|ups\[)",
        "label": "UPS 相关事件",
        "category": "电源",
    },
    "thermal_critical": {
        "regex": r"(critical temperature|thermal zone.*critical)",
        "label": "过热事件",
        "category": "温度",
    },
}


# ── 输入解析：自动处理 tgz / 目录 / 单文件 ─────────────────

def resolve_input(input_path: str) -> dict:
    """
    解析用户输入路径，返回日志文件路径字典。
    支持：.tgz 诊断包、目录、单文件。
    返回：{"journal": path, "kern": path_or_None, "sysinfo": path_or_None, "tmpdir": tmpdir_or_None}
    """
    input_path = os.path.abspath(input_path)

    # 情况 1：tgz 诊断包 → 解压
    if input_path.endswith(".tgz") or input_path.endswith(".tar.gz"):
        print(f"[INFO] 检测到 tgz 诊断包，正在解压...")
        return _extract_tgz(input_path)

    # 情况 2：目录 → 查找
    if os.path.isdir(input_path):
        print(f"[INFO] 输入为目录，正在查找日志文件...")
        return _find_in_dir(input_path)

    # 情况 3：单文件 → 直接使用
    if os.path.isfile(input_path):
        parent = os.path.dirname(input_path)
        basename = os.path.basename(input_path)
        result = {"journal": input_path, "kern": None, "sysinfo": None, "tmpdir": None}

        # 同目录下查找 kern.log
        kern_candidate = os.path.join(parent, "kern.log")
        if os.path.isfile(kern_candidate) and basename != "kern.log":
            result["kern"] = kern_candidate
            print(f"[INFO] 自动关联: {kern_candidate}")

        # 向上查找 sysinfo.json
        sysinfo_candidate = _find_sysinfo(parent)
        if sysinfo_candidate:
            result["sysinfo"] = sysinfo_candidate
            print(f"[INFO] 自动关联: {sysinfo_candidate}")

        return result

    print(f"[ERROR] 输入路径无效: {input_path}", file=sys.stderr)
    sys.exit(1)


def _find_sysinfo(root_dir: str) -> str:
    """在目录中递归查找 sysinfo.json"""
    for dirpath, dirnames, filenames in os.walk(root_dir):
        if "sysinfo.json" in filenames:
            return os.path.join(dirpath, "sysinfo.json")
    return None


def _extract_tgz(tgz_path: str) -> dict:
    """解压 tgz 并找到日志文件"""
    tmpdir = tempfile.mkdtemp(prefix="nas_diag_")
    try:
        with tarfile.open(tgz_path, "r:gz") as tar:
            tar.extractall(path=tmpdir, filter="fully_trusted")
    except Exception as e:
        print(f"[ERROR] 解压失败: {e}", file=sys.stderr)
        shutil.rmtree(tmpdir, ignore_errors=True)
        sys.exit(1)

    return _find_in_dir(tmpdir, tmpdir)


def _find_in_dir(root_dir: str, tmpdir: str = None) -> dict:
    """在目录中递归查找 journal-5days.log、kern.log 和 sysinfo.json"""
    journal_path = None
    kern_path = None
    sysinfo_path = None

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for f in filenames:
            # 优先匹配 journal-5days.log
            if f == "journal-5days.log" and not journal_path:
                journal_path = os.path.join(dirpath, f)
            # kern.log（排除 kern.log.1 等轮转文件）
            if f == "kern.log":
                kern_path = os.path.join(dirpath, f)
            # sysinfo.json
            if f == "sysinfo.json" and not sysinfo_path:
                sysinfo_path = os.path.join(dirpath, f)

    if not journal_path:
        print(f"[ERROR] 未找到 journal-5days.log", file=sys.stderr)
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)
        sys.exit(1)

    print(f"[INFO] 日志文件: {journal_path}")
    if kern_path:
        print(f"[INFO] 内核日志: {kern_path}")
    if sysinfo_path:
        print(f"[INFO] 系统信息: {sysinfo_path}")

    return {"journal": journal_path, "kern": kern_path, "sysinfo": sysinfo_path, "tmpdir": tmpdir}


# ── 日志解析 ──────────────────────────────────────────────────

def extract_timestamp(line: str) -> str:
    """从日志行提取时间戳，支持 syslog 与 ISO 8601 格式"""
    # syslog: Jul 06 23:50:08
    syslog_match = re.match(r"^(\w{3}\s+\d+\s+\d{2}:\d{2}:\d{2})", line)
    if syslog_match:
        return syslog_match.group(1)
    # ISO 8601: 2026-07-06T15:49:35.268166+08:00
    iso_match = re.match(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[+-]\d{2}:\d{2})?)", line)
    if iso_match:
        return iso_match.group(1)
    return "未知"


def parse_journal_timeline(filepath: str, source: str = "journal") -> list:
    """从日志文件提取关键事件时间线
    
    source: 'journal' 使用 journal-5days.log 专用的 '-- Boot' 标记作为启动事件
            'kern'    使用 kern.log 中的 'Linux version' 作为启动事件
    """
    events = []
    if not filepath:
        return events

    # journal 与 kern.log 的启动标记不同，避免同一启动被重复计数
    boot_regex = r"-- Boot [a-f0-9]+" if source == "journal" else r"Linux version"

    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line_num, line in enumerate(f, 1):
                for pattern_name, pattern_info in PATTERNS.items():
                    regex = pattern_info["regex"]
                    if pattern_name == "kernel_boot":
                        regex = boot_regex
                    if re.search(regex, line, re.IGNORECASE):
                        events.append({
                            "line": line_num,
                            "timestamp": extract_timestamp(line),
                            "type": pattern_name,
                            "label": pattern_info["label"],
                            "category": pattern_info["category"],
                            "raw": line.strip()[:200],
                            "source": source,
                        })
    except FileNotFoundError:
        print(f"[ERROR] 文件未找到: {filepath}", file=sys.stderr)

    return events


# ── 判定逻辑 ──────────────────────────────────────────────────

def classify_shutdown(events: list) -> dict:
    """根据事件列表判定关机类型"""
    boot_events = [e for e in events if e["type"] == "kernel_boot"]
    shutdown_events = [e for e in events if e["type"] in (
        "docker_shutdown", "postgres_shutdown", "system_shutdown_log", "system_shutdown"
    )]
    panic_events = [e for e in events if e["type"] in ("kernel_panic", "kernel_oops")]
    missing_flag = any(e["type"] == "last_safe_shutdown_missing" for e in events)
    abnormal_notify = any(e["type"] == "abnormal_shutdown_notify" for e in events)

    has_clean_shutdown = len(shutdown_events) > 0
    has_panic = len(panic_events) > 0

    if has_clean_shutdown and not has_panic:
        if missing_flag and abnormal_notify:
            verdict = "假阳性"
            detail = "系统执行了完整正常关机流程，但标志文件未成功写入，导致下次启动被判为异常关机"
            advice = "设备硬件正常，数据安全不受影响。这是固件的已知假阳性问题，如频繁出现可升级到最新固件。"
        else:
            verdict = "正常关机"
            detail = "系统执行了正常关机流程，所有服务有序停止"
            advice = "设备运行正常，无需处理。"
    elif has_panic:
        verdict = "真异常 — 内核崩溃"
        detail = "内核发生 panic/oops 后系统强制重启"
        advice = "检查内核崩溃堆栈定位根因，可能需要升级固件或排查硬件内存问题。"
    elif not has_clean_shutdown:
        if boot_events:
            verdict = "真异常 — 疑似电源断电或系统崩溃"
            detail = f"日志中检测到 {len(boot_events)} 次内核启动，但在每次启动前均未发现系统级正常关机信号，日志在运行中突然中断"
            advice = "这是真实异常关机。建议检查：1) 电源线是否松脱 2) 是否配置 UPS 3) 是否有过热保护触发。由于短时间内多次发生，优先排查电源适配器、插座或电源模块。"
        else:
            verdict = "疑似真异常 — 断电或系统崩溃"
            detail = "未检测到任何正常关机信号，日志在运行中突然中断"
            advice = "建议检查：1) 电源线是否松脱 2) 是否配置 UPS 3) 是否有过热保护触发。如果频繁出现，需排查硬件电源模块。"
    else:
        verdict = "需进一步排查"
        detail = "证据不足以判定"
        advice = "请提供完整的 kern.log 和 journal 日志进一步分析。"

    return {
        "verdict": verdict,
        "detail": detail,
        "advice": advice,
        "boot_count": len(boot_events),
        "has_clean_shutdown": has_clean_shutdown,
        "has_panic": has_panic,
        "missing_flag": missing_flag,
    }


def extract_os_info(journal_path: str, sysinfo_path: str = None, tgz_path: str = None) -> dict:
    """从日志 / sysinfo.json / tgz 文件名提取系统信息"""
    info = {"product": "UGOS Pro NAS", "firmware": "-", "platform": "-", "sn": "-", "device_name": "-"}

    # 1. 优先从 sysinfo.json 读取
    if sysinfo_path and os.path.isfile(sysinfo_path):
        try:
            with open(sysinfo_path, "r", encoding="utf-8", errors="ignore") as f:
                sysinfo = json.load(f)
            info["sn"] = sysinfo.get("sn", info["sn"])
            info["firmware"] = sysinfo.get("systemVersion", info["firmware"])
            info["platform"] = sysinfo.get("platform", info["platform"])
            info["device_name"] = sysinfo.get("deviceName", info["device_name"])
        except Exception as e:
            print(f"[WARN] 解析 sysinfo.json 失败: {e}", file=sys.stderr)

    # 2. 从 tgz 文件名解析 SN
    if tgz_path:
        sn = re.search(r"diag_(\w+)_", os.path.basename(tgz_path))
        if sn:
            info["sn"] = sn.group(1)

    # 3. 从日志内容解析补充信息（读取完整文件，DMI 信息可能位于较后位置）
    try:
        with open(journal_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        if info["firmware"] == "-":
            fw = re.search(r"UGOS_PRO_VERSION[= ]+(\S+)", content)
            if fw:
                info["firmware"] = fw.group(1)

        if info["platform"] == "-":
            plat = re.search(r"(aarch64|x86_64|armv7l)", content)
            if plat:
                info["platform"] = plat.group(1)

        # 从 DMI 行提取设备型号，例如 DMI: UGREEN DXP480T Plus
        model = re.search(r"DMI:\s*UGREEN\s+([^/,]+)", content, re.IGNORECASE)
        if model:
            info["product"] = f"UGREEN {model.group(1).strip()}"
        elif info["platform"] != "-":
            info["product"] = f"UGOS Pro NAS ({info['platform']})"

        if info["sn"] == "-":
            sn = re.search(r"SN[= ]+(\w+)", content)
            if sn:
                info["sn"] = sn.group(1)

    except FileNotFoundError:
        pass

    return info


# ── HTML 报告生成 ─────────────────────────────────────────────

def generate_html(events, classification, os_info, output_path):
    """生成结构化 HTML 报告"""
    boot_events = [e for e in events if e["type"] == "kernel_boot"]
    key_events = [e for e in events if e["type"] != "kernel_boot"]
    key_events.sort(key=lambda x: x["line"])

    boot_rows = ""
    for i, be in enumerate(boot_events, 1):
        src = be.get("source", "journal")
        boot_rows += f"<tr><td>#{i}</td><td>{be['timestamp']}</td><td>{src}</td><td>第 {be['line']} 行</td></tr>"

    evidence_rows = ""
    for ev in key_events:
        cat_badge = {
            "服务": '<span class="badge badge-service">服务</span>',
            "系统": '<span class="badge badge-system">系统</span>',
            "通知": '<span class="badge badge-notify">通知</span>',
            "标志文件": '<span class="badge badge-flag">标志文件</span>',
            "内核": '<span class="badge badge-kernel">内核</span>',
            "电源": '<span class="badge badge-power">电源</span>',
            "温度": '<span class="badge badge-temp">温度</span>',
        }.get(ev.get("category", ""), "")

        evidence_rows += (
            f"<tr><td>{ev['label']}</td><td>{ev['timestamp']}</td>"
            f"<td>{cat_badge}</td><td>第 {ev['line']} 行</td>"
            f"<td><code>{ev['raw'][:150]}</code></td></tr>"
        )

    verdict_color = (
        "#e74c3c" if "真异常" in classification["verdict"]
        else "#f39c12" if "疑似" in classification["verdict"]
        else "#27ae60"
    )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NAS 异常关机诊断报告</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; background: #f5f6fa; color: #2c3e50; }}
.container {{ max-width: 1000px; margin: 0 auto; padding: 24px; }}
.header {{ background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
.header h1 {{ font-size: 22px; margin-bottom: 16px; }}
.info-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }}
.info-item .label {{ font-size: 12px; color: #95a5a6; margin-bottom: 4px; }}
.info-item .value {{ font-size: 16px; font-weight: 600; }}
.verdict {{ background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-left: 5px solid {verdict_color}; }}
.verdict h2 {{ font-size: 18px; color: {verdict_color}; margin-bottom: 12px; }}
.verdict .detail {{ font-size: 15px; line-height: 1.8; color: #555; }}
.verdict .advice {{ margin-top: 12px; padding: 12px 16px; background: #f8f9fa; border-radius: 8px; font-size: 14px; line-height: 1.7; }}
.section {{ background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
.section h3 {{ font-size: 16px; margin-bottom: 14px; padding-bottom: 10px; border-bottom: 1px solid #eee; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #f0f0f0; }}
th {{ background: #fafbfc; font-weight: 600; color: #666; font-size: 13px; }}
code {{ font-family: "Cascadia Code","Consolas",monospace; font-size: 12px; background: #f0f0f0; padding: 2px 6px; border-radius: 4px; word-break: break-all; }}
.badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 12px; font-weight: 600; }}
.badge-service {{ background: #e8f4fd; color: #2980b9; }}
.badge-system {{ background: #e8f8f5; color: #1abc9c; }}
.badge-notify {{ background: #fef9e7; color: #f39c12; }}
.badge-flag {{ background: #f5eef8; color: #8e44ad; }}
.badge-kernel {{ background: #fdecea; color: #e74c3c; }}
.badge-power {{ background: #eaf2f8; color: #2c3e50; }}
.badge-temp {{ background: #ffeaa7; color: #d63031; }}
.footer {{ text-align: center; font-size: 12px; color: #b2bec3; padding: 20px; }}
</style>
</head>
<body>
<div class="container">
<div class="header">
  <h1>🔍 NAS 异常关机诊断报告</h1>
  <div class="info-grid">
    <div class="info-item"><div class="label">设备型号</div><div class="value">{os_info['product']}</div></div>
    <div class="info-item"><div class="label">固件版本</div><div class="value">{os_info['firmware']}</div></div>
    <div class="info-item"><div class="label">平台</div><div class="value">{os_info['platform']}</div></div>
    <div class="info-item"><div class="label">序列号</div><div class="value">{os_info['sn']}</div></div>
  </div>
</div>
<div class="verdict">
  <h2>📋 结论：{classification['verdict']}</h2>
  <div class="detail">{classification['detail']}</div>
  <div class="advice">💡 <strong>处理建议：</strong>{classification['advice']}</div>
</div>
<div class="section">
  <h3>📅 内核启动时间线（共 {classification['boot_count']} 次启动）</h3>
  <table>
    <tr><th>序号</th><th>时间</th><th>日志行号</th></tr>
    {boot_rows}
  </table>
</div>
<div class="section">
  <h3>🔑 关键证据汇总</h3>
  <table>
    <tr><th>事件</th><th>时间</th><th>分类</th><th>日志行号</th><th>原始日志</th></tr>
    {evidence_rows}
  </table>
</div>
<div class="section">
  <h3>🩺 判定逻辑</h3>
  <table>
    <tr><th>检查项</th><th>结果</th></tr>
    <tr><td>系统级正常关机信号</td><td>{'✅ 检测到' if classification['has_clean_shutdown'] else '❌ 未检测到'}</td></tr>
    <tr><td>内核 Panic/Oops</td><td>{'⚠️ 检测到' if classification['has_panic'] else '✅ 未检测到'}</td></tr>
    <tr><td>标志文件 .last__safe_shutdown</td><td>{'❌ 缺失' if classification['missing_flag'] else '✅ 存在'}</td></tr>
    <tr><td>abnormal_shutdown 通知</td><td>{'🔔 已触发' if any(e['type']=='abnormal_shutdown_notify' for e in events) else '✅ 未触发'}</td></tr>
  </table>
</div>
<div class="footer">
  本报告由 UGOS Pro NAS 异常关机分析器自动生成 · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
</div>
</div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path


# ── 入口 ──────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("用法: python generate_report.py <tgz诊断包|日志文件|日志目录> [输出HTML路径]")
        print("示例: python generate_report.py diag_xxx_20260706.tgz report.html")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    # 自动解析输入（tgz/目录/文件）
    files = resolve_input(input_path)
    journal_path = files["journal"]
    kern_path = files["kern"]
    sysinfo_path = files.get("sysinfo")
    tmpdir = files.get("tmpdir")

    # 分析
    events = parse_journal_timeline(journal_path, source="journal")
    kern_events = parse_journal_timeline(kern_path, source="kern") if kern_path else []

    if not events and not kern_events:
        print("[ERROR] 未从日志中找到任何关键事件", file=sys.stderr)
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)
        sys.exit(1)

    all_events = events + kern_events
    classification = classify_shutdown(all_events)
    os_info = extract_os_info(journal_path, sysinfo_path, input_path if input_path.endswith((".tgz", ".tar.gz")) else None)

    # 终端摘要
    print(f"\n{'='*60}")
    print(f"  NAS 异常关机诊断分析")
    print(f"{'='*60}")
    print(f"  设备型号: {os_info['product']}")
    print(f"  固件版本: {os_info['firmware']}")
    print(f"  平台: {os_info['platform']}")
    print(f"  内核启动次数: {classification['boot_count']}")
    print(f"  系统级正常关机信号: {'有' if classification['has_clean_shutdown'] else '无'}")
    print(f"  内核 Crash: {'有' if classification['has_panic'] else '无'}")
    print(f"  标志文件: {'缺失' if classification['missing_flag'] else '存在'}")
    print(f"{'='*60}")
    print(f"  结论: {classification['verdict']}")
    print(f"{'='*60}\n")

    # 生成 HTML 报告
    if output_path:
        generate_html(all_events, classification, os_info, output_path)
        print(f"[OK] HTML 报告已生成: {output_path}")

    # 清理临时目录
    if tmpdir:
        shutil.rmtree(tmpdir, ignore_errors=True)
        print(f"[INFO] 已清理临时目录")


if __name__ == "__main__":
    main()
