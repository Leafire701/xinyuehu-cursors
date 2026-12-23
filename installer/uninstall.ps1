[CmdletBinding()]
param(
    [string]$InstallDir,
    [string]$StateDir,
    [string]$RegistryKey = 'HKCU:\Control Panel\Cursors',
    [switch]$NoActivate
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
    $backup = Join-Path $StateDir 'previous-cursors.reg'
    $backupNames = Join-Path $StateDir 'previous-cursor-names.json'
    if (-not (Test-Path -LiteralPath $backup -PathType Leaf)) {
        throw "找不到安装前的指针备份：$backup。无法自动恢复。"
    }
    if (-not (Test-Path -LiteralPath $RegistryKey)) {
        throw "找不到注册表项：$RegistryKey"
    }

    # Import the original HKCU\Control Panel\Cursors snapshot.
    & reg.exe import $backup | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "reg.exe import 失败，原设置备份仍保留在：$backup"
    }

    # If a role (for example Pin or Person) did not exist before installation,
    # the merge-import leaves our new value behind. Remove only those new names.
    if (Test-Path -LiteralPath $backupNames -PathType Leaf) {
        $originalNames = @((Get-Content -LiteralPath $backupNames -Raw -Encoding UTF8 | ConvertFrom-Json))
        $managed = @('Arrow','Help','AppStarting','Wait','Crosshair','IBeam','NWPen','No',
                     'SizeNS','SizeWE','SizeNWSE','SizeNESW','SizeAll','UpArrow','Hand','Pin','Person')
        foreach ($name in $managed) {
            if ($originalNames -notcontains $name) {
                Remove-ItemProperty -LiteralPath $RegistryKey -Name $name -ErrorAction SilentlyContinue
            }
        }
    }

    if (-not $NoActivate) {
        if (-not ('Xinyuehu.NativeCursors' -as [type])) {
            Add-Type -Namespace Xinyuehu -Name NativeCursors -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true)]
public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
'@
        }
        if (-not [Xinyuehu.NativeCursors]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)) {
            throw "注册表已恢复，但系统未能立即刷新指针。请重新登录 Windows。"
        }
    }

    # The backup is now consumed. Keeping the installed pixels is harmless;
    # the README explains the folder can be removed manually.
    Remove-Item -LiteralPath $backup -Force
    if (Test-Path -LiteralPath $backupNames) { Remove-Item -LiteralPath $backupNames -Force }
    $stateFile = Join-Path $StateDir 'install.json'
    if (Test-Path -LiteralPath $stateFile) { Remove-Item -LiteralPath $stateFile -Force }
    if (Test-Path -LiteralPath $StateDir) {
        $left = @(Get-ChildItem -LiteralPath $StateDir -Force -ErrorAction SilentlyContinue)
        if ($left.Count -eq 0) { Remove-Item -LiteralPath $StateDir -Force -ErrorAction SilentlyContinue }
    }

    Write-Host ""
    Write-Host "  已恢复安装前的鼠标指针设置。" -ForegroundColor Yellow
    Write-Host "  安装时复制的像素文件仍位于：$InstallDir"
    Write-Host "  该文件夹不影响系统，可手动删除。"
    Write-Host ""
    exit 0
}
catch {
    Write-Host ""
    Write-Host "恢复失败：$($_.Exception.Message)" -ForegroundColor Red
    Write-Host "请勿删除备份，并可在重试前检查：$RegistryKey"
    exit 1
}
