# 图书馆信息管理系统 - 数据库初始化脚本
param(
    [string]$MySqlUser = "root",
    [string]$MySqlPassword = "123456",
    [string]$MySqlHost = "127.0.0.1",
    [int]$MySqlPort = 3306
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SqlDir = Join-Path (Split-Path -Parent $ScriptDir) "sql"

$mysql = "mysql"
$args = @("-h", $MySqlHost, "-P", $MySqlPort, "-u", $MySqlUser, "--default-character-set=utf8mb4")
if ($MySqlPassword) { $args += @("-p$MySqlPassword") }

$files = @(
    "01_schema.sql",
    "02_seed_data.sql",
    "03_functions.sql",
    "04_procedures.sql",
    "05_triggers.sql"
)

Write-Host "正在初始化 library_db 数据库..." -ForegroundColor Cyan
Push-Location $SqlDir
try {
    foreach ($f in $files) {
        Write-Host "  执行 $f"
        if ($f -eq "01_schema.sql") {
            cmd /c "mysql -h $MySqlHost -P $MySqlPort -u $MySqlUser -p$MySqlPassword --default-character-set=utf8mb4 < $f"
        } else {
            cmd /c "mysql -h $MySqlHost -P $MySqlPort -u $MySqlUser -p$MySqlPassword --default-character-set=utf8mb4 library_db < $f"
        }
        if ($LASTEXITCODE -ne 0) { throw "执行 $f 失败" }
    }
} finally {
    Pop-Location
}
Write-Host "数据库初始化完成!" -ForegroundColor Green
