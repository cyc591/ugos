# cleanup-diag-dir.ps1 — 诊断包解压目录一键删除
# 用法: powershell -ExecutionPolicy Bypass -File cleanup-diag-dir.ps1 -Dir "D:\桌面\ai日志分析路径\diag_XXX"
# 2026-11-26 v2 固化：修复两个实战坑
#   坑1: Get-ChildItem 对 \\?\ 前缀路径枚举出的 FullName 会丢失 \\?\ 前缀，
#        直接拿去调 .NET Delete 实际传的是普通路径，WinAPI 拒绝尾点文件 -> 删失败。
#        修正: 删除前剥离并显式重建 \\?\ 前缀。
#   坑2: PowerShell 5.1 默认按 ANSI 读 .ps1，中文输出乱码。输出统一英文。
#   坑3: 直接 powershell -File 运行会被 Execution Policy 拦截，必须加 -ExecutionPolicy Bypass。
# 链路: icacls 重置 ACL -> \\?\ 枚举全量 -> 显式重建前缀强删尾点文件/目录 -> .NET 整删
param([Parameter(Mandatory=$true)][string]$Dir)

# Safety gate: only diag_* extracted folders may be deleted. Pure ASCII check
# (no Chinese literals here - PowerShell 5.1 reads .ps1 as ANSI by default).
$base = Split-Path -Leaf $Dir
if ($base -notlike 'diag_*') {
    Write-Output "SAFETY SKIP: not a diag_* folder -> $Dir"
    exit 0
}

if (-not (Test-Path $Dir)) { Write-Output "NOT FOUND: $Dir"; exit 0 }

icacls $Dir /reset /t /c /q 2>$null | Out-Null

$full = '\\?\' + $Dir.TrimEnd('\')
$items = @(Get-ChildItem $full -Recurse -Force)
Write-Output ("enumerated: " + $items.Count + " entries")

foreach ($i in $items) {
    if ($i.Name -match '\.$') {
        $raw = $i.FullName -replace '^\\\\\?\\', ''
        $fixed = '\\?\' + $raw
        try {
            if ($i.PSIsContainer) { [System.IO.Directory]::Delete($fixed, $true) }
            else { [System.IO.File]::Delete($fixed) }
            Write-Output ("deleted dot-entry: " + $fixed)
        } catch {
            Write-Output ("FAILED dot-entry: " + $fixed + " | " + $_.Exception.Message)
        }
    }
}

try {
    [System.IO.Directory]::Delete($Dir, $true)
} catch {
    Write-Output ("DELETE FAILED: " + $_.Exception.Message)
    exit 1
}

if (Test-Path $Dir) { Write-Output "STILL EXISTS: $Dir"; exit 1 }
Write-Output "DELETED OK: $Dir"
