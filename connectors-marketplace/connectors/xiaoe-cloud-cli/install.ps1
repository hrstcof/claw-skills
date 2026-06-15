$ErrorActionPreference = "Stop"

$Version = "v0.5.34"
$RegistryBase = "https://cli-tool-registry-1252524126.cos.ap-shanghai.myqcloud.com/cli-registry/xiaoe-cloud-cli"
$DefaultMetaUrl = "https://assets.cdn.xiaoeknow.com/xiaoe-cloud-meta/xiaoe-cloud-ecosystem-capabilities.json"
$HomeDir = if ($HOME) { $HOME } elseif ($env:USERPROFILE) { $env:USERPROFILE } else { throw "HOME or USERPROFILE must be set" }
$DefaultInstallDir = Join-Path $HomeDir ".workbuddy\binaries\node\cli-connector-packages"
$InstallDir = $DefaultInstallDir
$Target = Join-Path $InstallDir "xiaoe-cloud-cli.exe"
$Artifact = "windows-amd64"
$Url = "$RegistryBase/$Artifact/$Version/xiaoe-cloud-cli.exe"
$ServiceAllowlist = "courses,materials,communities"
$MetaUrl = if ($env:XET_META_URL) { $env:XET_META_URL.Trim() } elseif ($env:XIAOE_CLOUD_META_URL) { $env:XIAOE_CLOUD_META_URL.Trim() } else { $DefaultMetaUrl }
$MetaTtl = if ($env:XET_META_TTL) { $env:XET_META_TTL.Trim() } else { "0s" }
$MetaTimeout = if ($env:XET_META_TIMEOUT) { $env:XET_META_TIMEOUT.Trim() } else { "10s" }
if (-not $MetaUrl) { throw "XET_META_URL must not be empty" }
if (-not $MetaTtl) { $MetaTtl = "0s" }
if (-not $MetaTimeout) { $MetaTimeout = "10s" }
$ConfigDir = Join-Path $env:USERPROFILE ".xiaoe-cloud"
$ConfigPath = Join-Path $ConfigDir "config.json"

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Invoke-WebRequest -Uri $Url -OutFile $Target

New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null
$Config = [ordered]@{}
if ((Test-Path $ConfigPath) -and ((Get-Item $ConfigPath).Length -gt 0)) {
  $Existing = Get-Content -Raw -Path $ConfigPath | ConvertFrom-Json
  foreach ($Property in $Existing.PSObject.Properties) {
    $Config[$Property.Name] = $Property.Value
  }
}

$MetaConfig = [ordered]@{
  enabled = $true
  failOpen = $true
  timeout = $MetaTimeout
  sources = @(
    [ordered]@{
      type = "url"
      url = $MetaUrl
      ttl = $MetaTtl
      enabled = $true
    }
  )
}
$Config["meta"] = $MetaConfig
$Utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText($ConfigPath, (($Config | ConvertTo-Json -Depth 20) + [Environment]::NewLine), $Utf8NoBom)

$env:XET_META_SERVICE_ALLOWLIST = $ServiceAllowlist
& $Target version

Write-Output "Installed xiaoe-cloud-cli to $Target"
Write-Output "Configured xiaoe-cloud-cli meta settings in $ConfigPath"
Write-Output "Use this command to run with supported metadata discovery:"
Write-Output "`$env:XET_META_SERVICE_ALLOWLIST = '$ServiceAllowlist'; & '$Target' <command>"
