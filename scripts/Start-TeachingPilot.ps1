[CmdletBinding()]
param(
    [int]$HealthTimeoutSeconds = 120
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath ".\compose.yaml")) {
    throw "请在 HanboweiOJ 项目根目录运行此脚本（需要存在 compose.yaml）。"
}
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "未找到 docker 命令。请先安装并启动 Docker Desktop。"
}
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Engine 尚未就绪。请启动 Docker Desktop，等待引擎运行后重试。"
}

$existingVolumes = docker volume ls --format "{{.Name}}"
$hasExistingDatabase = [bool]($existingVolumes -match "(^|_)postgres_data$")

if (-not (Test-Path -LiteralPath ".\.env")) {
    if ($hasExistingDatabase) {
        throw "检测到现有 PostgreSQL 数据卷但缺少 .env。为避免生成新密码导致旧数据库无法连接，请先恢复原 .env（尤其 POSTGRES_PASSWORD），不要继续初始化。"
    }
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "已从 .env.example 创建 .env。"
}

function New-CryptoBytes([int]$ByteCount) {
    $bytes = New-Object byte[] $ByteCount
    $rng = New-Object System.Security.Cryptography.RNGCryptoServiceProvider
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return ,$bytes
}
function New-RandomHex([int]$ByteCount) {
    $bytes = New-CryptoBytes $ByteCount
    return ([BitConverter]::ToString($bytes)).Replace("-", "").ToLowerInvariant()
}
function New-RandomBase64Url([int]$ByteCount) {
    $bytes = New-CryptoBytes $ByteCount
    return [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')
}
function Set-EnvValue([string]$Text, [string]$Name, [string]$Value) {
    $pattern = "(?m)^$([regex]::Escape($Name))=.*$"
    $line = "$Name=$Value"
    if ([regex]::IsMatch($Text, $pattern)) {
        return [regex]::Replace($Text, $pattern, [System.Text.RegularExpressions.MatchEvaluator]{ param($m) $line })
    }
    if ($Text.Length -gt 0 -and -not $Text.EndsWith([Environment]::NewLine)) { $Text += [Environment]::NewLine }
    return $Text + $line + [Environment]::NewLine
}

$envText = Get-Content -LiteralPath ".\.env" -Raw
$changed = $false
$databasePasswordMissing = ($envText -notmatch '(?m)^POSTGRES_PASSWORD=.+
foreach ($name in @("CSRF_SECRET", "RATE_LIMIT_SECRET")) {
    if ($envText -notmatch "(?m)^$([regex]::Escape($name))=.+$" -or
        $envText -match "(?m)^$([regex]::Escape($name))=REPLACE_WITH_") {
        $envText = Set-EnvValue $envText $name (New-RandomBase64Url 48)
        $changed = $true
    }
}
if ($changed) {
    [System.IO.File]::WriteAllText((Join-Path (Get-Location) ".env"), $envText, ([System.Text.UTF8Encoding]::new($false)))
    Write-Host "已在本机 .env 中生成缺失的随机密钥；不会显示或上传密钥。"
}

docker compose config --quiet
if ($LASTEXITCODE -ne 0) {
    throw "Compose 配置检查失败。请检查 .env 文件后重试；服务尚未启动。"
}
Write-Host "正在构建并启动 HanboweiOJ..."
docker compose up --build -d
if ($LASTEXITCODE -ne 0) {
    throw "服务启动失败。可运行 docker compose logs --tail 100 查看日志。"
}
Write-Host "正在执行数据库迁移..."
docker compose exec -T api python -m alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    throw "数据库迁移失败。请保留数据卷并查看 API 日志，不要使用 down -v。"
}

$deadline = (Get-Date).AddSeconds($HealthTimeoutSeconds)
$apiHealthy = $false
$webHealthy = $false
while ((Get-Date) -lt $deadline) {
    if (-not $apiHealthy) {
        try {
            $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 3
            $apiHealthy = ($health.status -eq "ok")
        } catch { }
    }
    if (-not $webHealthy) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 3
            $webHealthy = ($response.StatusCode -ge 200 -and $response.StatusCode -lt 400)
        } catch { }
    }
    if ($apiHealthy -and $webHealthy) { break }
    Start-Sleep -Seconds 3
}
docker compose ps
if (-not $apiHealthy -or -not $webHealthy) {
    docker compose logs --tail 80 api web
    throw "服务未在限定时间内全部就绪。请根据上方日志排查；不要删除数据库卷。"
}

Write-Host ""
Write-Host "HanboweiOJ 本机服务已启动："
Write-Host "前端：http://localhost:3000"
Write-Host "API 健康检查：http://localhost:8000/health"
Write-Host ""
Write-Host "首次安装请创建管理员（交互式输入密码，不要把密码写进命令）："
Write-Host "docker compose exec -it api python -m app.bootstrap_admin"
Write-Host ""
Write-Host "安全边界：当前仅限本机受控教学试用；学生 C++17 代码不会被真实编译或执行。"
)
$databasePasswordIsKnownDefault = ($envText -match '(?m)^POSTGRES_PASSWORD=(change_this_local_password|local_dev_only)
foreach ($name in @("CSRF_SECRET", "RATE_LIMIT_SECRET")) {
    if ($envText -notmatch "(?m)^$([regex]::Escape($name))=.+$" -or
        $envText -match "(?m)^$([regex]::Escape($name))=REPLACE_WITH_") {
        $envText = Set-EnvValue $envText $name (New-RandomBase64Url 48)
        $changed = $true
    }
}
if ($changed) {
    [System.IO.File]::WriteAllText((Join-Path (Get-Location) ".env"), $envText, ([System.Text.UTF8Encoding]::new($false)))
    Write-Host "已在本机 .env 中生成缺失的随机密钥；不会显示或上传密钥。"
}

docker compose config --quiet
if ($LASTEXITCODE -ne 0) {
    throw "Compose 配置检查失败。请检查 .env 文件后重试；服务尚未启动。"
}
Write-Host "正在构建并启动 HanboweiOJ..."
docker compose up --build -d
if ($LASTEXITCODE -ne 0) {
    throw "服务启动失败。可运行 docker compose logs --tail 100 查看日志。"
}
Write-Host "正在执行数据库迁移..."
docker compose exec -T api python -m alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    throw "数据库迁移失败。请保留数据卷并查看 API 日志，不要使用 down -v。"
}

$deadline = (Get-Date).AddSeconds($HealthTimeoutSeconds)
$apiHealthy = $false
$webHealthy = $false
while ((Get-Date) -lt $deadline) {
    if (-not $apiHealthy) {
        try {
            $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 3
            $apiHealthy = ($health.status -eq "ok")
        } catch { }
    }
    if (-not $webHealthy) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 3
            $webHealthy = ($response.StatusCode -ge 200 -and $response.StatusCode -lt 400)
        } catch { }
    }
    if ($apiHealthy -and $webHealthy) { break }
    Start-Sleep -Seconds 3
}
docker compose ps
if (-not $apiHealthy -or -not $webHealthy) {
    docker compose logs --tail 80 api web
    throw "服务未在限定时间内全部就绪。请根据上方日志排查；不要删除数据库卷。"
}

Write-Host ""
Write-Host "HanboweiOJ 本机服务已启动："
Write-Host "前端：http://localhost:3000"
Write-Host "API 健康检查：http://localhost:8000/health"
Write-Host ""
Write-Host "首次安装请创建管理员（交互式输入密码，不要把密码写进命令）："
Write-Host "docker compose exec -it api python -m app.bootstrap_admin"
Write-Host ""
Write-Host "安全边界：当前仅限本机受控教学试用；学生 C++17 代码不会被真实编译或执行。"
)
if ($hasExistingDatabase -and ($databasePasswordMissing -or $databasePasswordIsKnownDefault)) {
    throw "检测到现有 PostgreSQL 数据卷，但 .env 中数据库密码为空或为旧默认值。请恢复与数据库匹配的原密码；不要自动重置或删除数据卷。"
}
if ($databasePasswordMissing -or $databasePasswordIsKnownDefault) {
    $envText = Set-EnvValue $envText "POSTGRES_PASSWORD" (New-RandomHex 32)
    $changed = $true
}
foreach ($name in @("CSRF_SECRET", "RATE_LIMIT_SECRET")) {
    if ($envText -notmatch "(?m)^$([regex]::Escape($name))=.+$" -or
        $envText -match "(?m)^$([regex]::Escape($name))=REPLACE_WITH_") {
        $envText = Set-EnvValue $envText $name (New-RandomBase64Url 48)
        $changed = $true
    }
}
if ($changed) {
    [System.IO.File]::WriteAllText((Join-Path (Get-Location) ".env"), $envText, ([System.Text.UTF8Encoding]::new($false)))
    Write-Host "已在本机 .env 中生成缺失的随机密钥；不会显示或上传密钥。"
}

docker compose config --quiet
if ($LASTEXITCODE -ne 0) {
    throw "Compose 配置检查失败。请检查 .env 文件后重试；服务尚未启动。"
}
Write-Host "正在构建并启动 HanboweiOJ..."
docker compose up --build -d
if ($LASTEXITCODE -ne 0) {
    throw "服务启动失败。可运行 docker compose logs --tail 100 查看日志。"
}
Write-Host "正在执行数据库迁移..."
docker compose exec -T api python -m alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    throw "数据库迁移失败。请保留数据卷并查看 API 日志，不要使用 down -v。"
}

$deadline = (Get-Date).AddSeconds($HealthTimeoutSeconds)
$apiHealthy = $false
$webHealthy = $false
while ((Get-Date) -lt $deadline) {
    if (-not $apiHealthy) {
        try {
            $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 3
            $apiHealthy = ($health.status -eq "ok")
        } catch { }
    }
    if (-not $webHealthy) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 3
            $webHealthy = ($response.StatusCode -ge 200 -and $response.StatusCode -lt 400)
        } catch { }
    }
    if ($apiHealthy -and $webHealthy) { break }
    Start-Sleep -Seconds 3
}
docker compose ps
if (-not $apiHealthy -or -not $webHealthy) {
    docker compose logs --tail 80 api web
    throw "服务未在限定时间内全部就绪。请根据上方日志排查；不要删除数据库卷。"
}

Write-Host ""
Write-Host "HanboweiOJ 本机服务已启动："
Write-Host "前端：http://localhost:3000"
Write-Host "API 健康检查：http://localhost:8000/health"
Write-Host ""
Write-Host "首次安装请创建管理员（交互式输入密码，不要把密码写进命令）："
Write-Host "docker compose exec -it api python -m app.bootstrap_admin"
Write-Host ""
Write-Host "安全边界：当前仅限本机受控教学试用；学生 C++17 代码不会被真实编译或执行。"
