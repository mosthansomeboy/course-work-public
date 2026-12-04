param(
    # 0 = 一直下, >0 = 只下 N 秒后退出(自测用)
    [int]$Seconds = 0,
    # 列间距: 1 = 每列都画, 2 = 隔一列画(更省 CPU, 更像经典效果)
    [int]$Spacing = 2,
    # 帧间隔毫秒
    [int]$Delay = 40
)

$ErrorActionPreference = 'Stop'
$logPath = Join-Path $PSScriptRoot 'rain_selftest.log'

try {
    # ---------- 控制台准备 ----------
    $w = [Console]::WindowWidth
    $h = [Console]::WindowHeight
    if ($w -lt 20) { $w = 80 }
    if ($h -lt 10) { $h = 24 }
    $h = $h - 1

    [Console]::CursorVisible = $false
    [Console]::Clear()

    # ---------- 列 / 字符集 ----------
    $xList = @()
    for ($x = 0; $x -lt $w; $x += $Spacing) { $xList += $x }
    $nCol = $xList.Count
    $chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ@#$&*+-/=<>[]{}:;'
    $nChar = $chars.Length

    # 每列: 头部所在行(可为负,表示还在屏幕上方)、拖尾长度、下落速度
    $headY = @()
    $trail = @()
    $speed = @()
    for ($i = 0; $i -lt $nCol; $i++) {
        $headY += (Get-Random -Minimum (-1 * $h) -Maximum 0)
        $trail += (Get-Random -Minimum 5 -Maximum 16)
        $speed += (Get-Random -Minimum 1 -Maximum 3)
    }

    $sw = [Diagnostics.Stopwatch]::StartNew()
    $frames = 0
    $deadline = if ($Seconds -gt 0) { [datetime]::Now.AddSeconds($Seconds) } else { $null }

    while ($true) {
        for ($i = 0; $i -lt $nCol; $i++) {
            $x = $xList[$i]
            $y = $headY[$i]

            if ($y -ge 0 -and $y -lt $h) {
                # 头部字符: 亮绿
                $ch = $chars[(Get-Random -Maximum $nChar)]
                [Console]::SetCursorPosition($x, $y)
                [Console]::ForegroundColor = [ConsoleColor]::Green
                [Console]::Write($ch)

                # 上一帧的头部降为拖尾: 暗绿
                if (($y - 1) -ge 0) {
                    [Console]::SetCursorPosition($x, ($y - 1))
                    [Console]::ForegroundColor = [ConsoleColor]::DarkGreen
                    [Console]::Write($chars[(Get-Random -Maximum $nChar)])
                }

                # 拖尾末端擦掉一格, 让雨有长度上限
                $ty = $y - $trail[$i]
                if ($ty -ge 0) {
                    [Console]::SetCursorPosition($x, $ty)
                    [Console]::ForegroundColor = [ConsoleColor]::Black
                    [Console]::Write(' ')
                }
            }

            $headY[$i] = $y + $speed[$i]

            # 整根雨柱落出屏幕后, 从屏幕上方重新开始
            if (($headY[$i] - $trail[$i]) -gt $h) {
                $headY[$i] = -1 * (Get-Random -Minimum 0 -Maximum $h)
                $trail[$i] = (Get-Random -Minimum 5 -Maximum 16)
                $speed[$i] = (Get-Random -Minimum 1 -Maximum 3)
            }
        }

        $frames++
        Start-Sleep -Milliseconds $Delay

        if ($null -ne $deadline -and [datetime]::Now -gt $deadline) { break }
    }

    $sw.Stop()
    [Console]::ForegroundColor = [ConsoleColor]::Gray
    [Console]::CursorVisible = $true
    [Console]::SetCursorPosition(0, $h)
    $fps = [math]::Round($frames / [math]::Max($sw.Elapsed.TotalSeconds, 0.001), 1)

    if ($Seconds -gt 0) {
        "OK frames=$frames fps=$fps width=$w height=$h cols=$nCol" |
            Set-Content -LiteralPath $logPath -Encoding utf8
        Write-Output "OK frames=$frames fps=$fps width=$w height=$h cols=$nCol"
    }
}
catch {
    "[ERROR] $($_.Exception.GetType().FullName): $($_.Exception.Message)" |
        Set-Content -LiteralPath $logPath -Encoding utf8
    [Console]::ForegroundColor = [ConsoleColor]::Red
    [Console]::WriteLine()
    Write-Output "[ERROR] $($_.Exception.GetType().FullName): $($_.Exception.Message)"
    exit 1
}
