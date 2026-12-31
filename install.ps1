# Run from a reviewed Throwaway checkout. No administrator privileges required.
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'The tray requires Windows.' }
function Invoke-ThrowawayUv {
    if (Get-Command uv -CommandType Application -ErrorAction SilentlyContinue) {
        & uv @args
    } elseif (Get-Command python -CommandType Application -ErrorAction SilentlyContinue) {
        & python -m uv @args
    } else {
        throw 'Install uv first. See https://docs.astral.sh/uv/'
    }
    if ($LASTEXITCODE -ne 0) { throw 'uv failed. Check the output above.' }
}
if ($env:CI -or -not [Environment]::UserInteractive -or [Console]::IsInputRedirected) {
    Write-Host 'Skipping optional Throwaway installation in noninteractive mode.'
    return
}
if ((Read-Host 'Install Throwaway for your Windows account and start its tray? [y/N]') -notmatch '^(y|yes)$') {
    return
}
Invoke-ThrowawayUv tool install $PSScriptRoot --python 3.12
Invoke-ThrowawayUv tool update-shell
$bin = Invoke-ThrowawayUv tool dir --bin
& (Join-Path $bin 'throwaway.exe') setup
if ($LASTEXITCODE -ne 0) { throw 'Tray setup failed.' }
Write-Host 'Open a new terminal to use throwaway. Enable Start at sign-in from the tray if desired.'
