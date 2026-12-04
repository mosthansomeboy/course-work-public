@echo off
rem ==========================================================
rem  代码雨 - cmd 窗口里的绿色字符雨
rem  用法: 双击运行       Ctrl+C 停止
rem        可选参数:  -Seconds 5  -Delay 20  -Spacing 2
rem  依赖: Windows 自带 powershell, 无需额外安装
rem ==========================================================
mode con: cols=120 lines=36 >nul 2>&1
title CODE RAIN
color 0A
cls

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0rain.ps1" -Delay 20 -Spacing 2 %*

rem 退出后恢复默认配色(Ctrl+C 中断时可能看不到光标, 窗口会随批处理结束关闭)
color 07
