[CmdletBinding()]
param(
    [string]$InstallDir,
    [string]$StateDir,
    [string]$RegistryKey = 'HKCU:\Control Panel\Cursors',
    [switch]$NoActivate,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($InstallDir)) {
    $local = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { [Environment]::GetFolderPath('LocalApplicationData') }
    $InstallDir = Join-Path $local 'Microsoft\Windows\Cursors\Xinyuehu'
}
if ([string]::IsNullOrWhiteSpace($StateDir)) {
    $local = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { [Environment]::GetFolderPath('LocalApplicationData') }
    $StateDir = Join-Path $local 'XinyuehuCursors'
}

try {
    $manifestPath = Join-Path $PSScriptRoot 'cursors.json'
    if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
        throw "未找到 cursors.json。请先完整解压后再双击 Install.bat。"
    }
    $manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if (@($manifest.roles).Count -ne 17) {
        throw "cursor manifest 无效：应包含 17 个指针角色。"
    }
    if (-not (Test-Path -LiteralPath $RegistryKey)) {
        throw "找不到注册表项：$RegistryKey"
    }

    # 1) Validate every source file before touching the system.
    $items = @()
    foreach ($role in $manifest.roles) {
        $rel = $role.file -replace '/', '\'
        $source = Join-Path $PSScriptRoot $rel
        if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
            throw "缺少光标文件：$rel"
        }
        $actualHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actualHash -ne ([string]$role.sha256).ToLowerInvariant()) {
            throw "文件校验失败（可能下载或解压损坏）：$rel"
        }
        $items += [pscustomobject]@{
            Registry = [string]$role.registry
            Source   = $source
            FileName = [System.IO.Path]::GetFileName($source)
        }
    }
    if ($items.Count -ne 17) { throw "角色清单不完整。" }

    if ($DryRun) {
        Write-Host "[DryRun] 将安装到：$InstallDir"
        Write-Host "[DryRun] 将备份当前指针到：$(Join-Path $StateDir 'previous-cursors.reg')"
        Write-Host "[DryRun] 将写入 17 个指针角色（不更改注册表，不激活）。"
        exit 0
    }

    # 2) Make a one-time backup of the user's original cursor configuration.
    New-Item -ItemType Directory -Force -Path $StateDir | Out-Null
    $backup = Join-Path $StateDir 'previous-cursors.reg'
    $backupNames = Join-Path $StateDir 'previous-cursor-names.json'
    if (-not (Test-Path -LiteralPath $backup)) {
        $regPath = $RegistryKey -replace '^HKCU:', 'HKCU' -replace '/', '\'
        & reg.exe export $regPath $backup /y | Out-Null
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $backup -PathType Leaf)) {
            throw "无法备份当前鼠标指针设置（reg.exe export 失败）。未做任何更改。"
        }
        $originalNames = @((Get-Item -LiteralPath $RegistryKey).GetValueNames() | Where-Object { $_ -ne '' })
        ConvertTo-Json -InputObject $originalNames -Depth 3 | Set-Content -LiteralPath $backupNames -Encoding UTF8
    }

    # 3) Copy validated files to the user-local install folder (no admin needed).
    $cursorDest = Join-Path $InstallDir 'cursors'
    New-Item -ItemType Directory -Force -Path $cursorDest | Out-Null
    foreach ($item in $items) {
        Copy-Item -LiteralPath $item.Source -Destination (Join-Path $cursorDest $item.FileName) -Force
    }
    Copy-Item -LiteralPath $manifestPath -Destination (Join-Path $InstallDir 'cursors.json') -Force
    foreach ($extra in @('uninstall.ps1', 'uninstall.bat', 'Uninstall.bat')) {
        $bring = Join-Path $PSScriptRoot $extra
        if (Test-Path -LiteralPath $bring -PathType Leaf) {
            Copy-Item -LiteralPath $bring -Destination (Join-Path $InstallDir $extra) -Force
        }
    }

    # 4) Point the 17 Windows cursor roles at the new files.
    foreach ($item in $items) {
        $destFile = Join-Path $cursorDest $item.FileName
        Set-ItemProperty -LiteralPath $RegistryKey -Name $item.Registry -Value $destFile
    }
    # The default value is the display name shown by the classic Mouse settings.
    Set-Item -LiteralPath $RegistryKey -Value "心月狐鼠标指针 v$($manifest.version)"

    $state = [ordered]@{
        name        = 'Xinyuehu Cursors'
        version     = [string]$manifest.version
        installDir  = $InstallDir
        registryKey = $RegistryKey
        installedAt = (Get-Date).ToString('o')
    }
    $state | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $StateDir 'install.json') -Encoding UTF8

    if (-not $NoActivate) {
        if (-not ('Xinyuehu.NativeCursors' -as [type])) {
            Add-Type -Namespace Xinyuehu -Name NativeCursors -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
'@
        }
        if (-not [Xinyuehu.NativeCursors]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)) {
            throw "光标文件已复制，但系统未能立即刷新指针。请重新登录 Windows 后再试。"
        }
    }

    Write-Host ""
    Write-Host "  心月狐鼠标指针 v$($manifest.version) 已安装。" -ForegroundColor Yellow
    Write-Host "  指针文件：$cursorDest"
    Write-Host "  恢复原指针：双击 $(Join-Path $InstallDir 'Uninstall.bat')"
    Write-Host "  原设置备份：$backup"
    Write-Host ""
    exit 0
}
catch {
    Write-Host ""
    Write-Host "安装失败：$($_.Exception.Message)" -ForegroundColor Red
    Write-Host "如果此前已出现部分更改，请运行 Uninstall.bat 或重新运行本脚本。"
    exit 1
}
