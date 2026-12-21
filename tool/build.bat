@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   打包 UGREEN 硬盘休眠排查工具
echo ============================================
echo.

where pyinstaller >nul 2>nul
if errorlevel 1 (
  echo [提示] 用 python -m PyInstaller 方式打包
  python -m PyInstaller --noconfirm --clean build.spec
) else (
  pyinstaller --noconfirm --clean build.spec
)

echo.
echo ============================================
echo   打包完成，exe 在 dist\ 目录
echo ============================================
pause
