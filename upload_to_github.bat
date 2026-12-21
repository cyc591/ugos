@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   上传到 GitHub（私有仓库）
echo ============================================
echo.
echo [重要] 本仓库含客户敏感信息，必须是 PRIVATE 仓库！
echo.

set /p REPO="请输入 GitHub 仓库完整地址 (https://github.com/账号/仓库.git): "
if "%REPO%"=="" goto :end

echo.
echo 正在初始化...
git init
git remote remove origin 2>nul
git remote add origin %REPO%
git add .
git commit -m "import: NAS tools, worklog, skills and evidence"
git branch -M main
echo.
echo 正在推送...
git push -u origin main

echo.
echo ============================================
echo   完成。请到 GitHub 网页确认仓库是 Private。
echo ============================================

:end
pause
