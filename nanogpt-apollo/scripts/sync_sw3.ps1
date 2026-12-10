<#
.SYNOPSIS
  Build SW3 cards on Windows, copy sw3-forms-v2 to Ubuntu, and run prepare + index remotely.
.EXAMPLE
  .\scripts\sync_sw3.ps1 -RemoteHost apollo@YOUR_UBUNTU_IP
  .\scripts\sync_sw3.ps1 -RemoteHost apollo@YOUR_UBUNTU_IP -Ver POSTACG -Collection apollo-sw3-v8-bge-m3
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$RemoteHost,
    [string]$RemoteDir = "~/ai/nanogpt-apollo/nanogpt-apollo",
    [string]$Ver = "TEKO",
    [string]$CorpusName = "corpus-v8-sw3",
    [string]$Collection = "apollo-sw3-v8-bge-m3",
    [string]$DdlDir = "D:\ddl_exports\sw3_07122026"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$OutDir = Join-Path $Root "data\private\sw3-forms-v2"

Write-Host "==> [1/3] Building SW3 cards locally (ver=$Ver)..."
& $Py (Join-Path $Root "scripts\build_sw3_pilot.py") `
    --ddl-dir $DdlDir --output $OutDir --ver $Ver --no-sql-in-corpus --overwrite
if ($LASTEXITCODE -ne 0) { throw "build_sw3_pilot.py failed" }

Write-Host "==> [2/3] Syncing sw3-forms-v2 to ${RemoteHost}:${RemoteDir}..."
ssh $RemoteHost "rm -rf $RemoteDir/data/private/sw3-forms-v2 && mkdir -p $RemoteDir/data/private/sw3-forms-v2"
if ($LASTEXITCODE -ne 0) { throw "ssh mkdir failed" }

scp -r (Join-Path $OutDir "source") (Join-Path $OutDir "sw3_lookup.sqlite") (Join-Path $OutDir "sw3_manifest.json") `
    "${RemoteHost}:${RemoteDir}/data/private/sw3-forms-v2/"
if ($LASTEXITCODE -ne 0) { throw "scp failed" }

Write-Host "==> [3/3] Running prepare + index on Ubuntu..."
ssh $RemoteHost "cd $RemoteDir && bash scripts/rebuild_sw3.sh --skip-build --corpus $CorpusName --collection $Collection"
if ($LASTEXITCODE -ne 0) { throw "remote rebuild_sw3.sh failed" }

Write-Host "Done: synced and indexed $CorpusName -> $Collection"
