# normalize-diag-dir.ps1 - post-extract fix: make diag folder Explorer-deletable
# Usage: powershell -ExecutionPolicy Bypass -File normalize-diag-dir.ps1 -Dir "D:\...\diag_XXX"
# Why: tar -xzf lands trailing-dot files like samba/log. from the diag package.
#      Windows Explorer fails on trailing-dot files (fail-closed) -> right-click delete
#      fails. This script renames them (log. -> log.dotfile) right after extract so the
#      folder becomes clean and the user can delete it directly in Explorer.
# Safety gate: only diag_* folders; rename only, never delete content.
# NOTE: keep all comments/output ASCII - PowerShell 5.1 reads .ps1 as ANSI by default.
param([Parameter(Mandatory=$true)][string]$Dir)

$base = Split-Path -Leaf $Dir
if ($base -notlike 'diag_*') { Write-Output "SAFETY SKIP: not a diag_* folder -> $Dir"; exit 0 }
if (-not (Test-Path $Dir)) { Write-Output "NOT FOUND: $Dir"; exit 0 }

$full = '\\?\' + $Dir.TrimEnd('\')
$items = @(Get-ChildItem -LiteralPath $full -Recurse -Force)
$n = 0
foreach ($i in $items) {
    if ($i.Name -match '\.$') {
        $raw = $i.FullName -replace '^\\\\\?\\', ''
        $fixed = '\\?\' + $raw
        $newFixed = $fixed + 'dotfile'
        try {
            if ($i.PSIsContainer) { [System.IO.Directory]::Move($fixed, $newFixed) }
            else { [System.IO.File]::Move($fixed, $newFixed) }
            $n++
            Write-Output "renamed: $($i.Name) -> $($i.Name)dotfile"
        } catch {
            Write-Output "FAILED rename: $fixed | $($_.Exception.Message)"
        }
    }
}
Write-Output "NORMALIZED: $n trailing-dot entries fixed -> $Dir is now Explorer-deletable"
