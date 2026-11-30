param([Parameter(Mandatory=$true)][string]$ConfigPath,[string]$OutputPath="./cad-diagnostics.json")
$ErrorActionPreference="Stop"
if (!(Test-Path -LiteralPath $ConfigPath -PathType Leaf)) { throw "Configuration file missing" }
$entries=@();$line=0
foreach($s in Get-Content -LiteralPath $ConfigPath){$line++;if($s -match '^\s*([^!#\s]+)\s+(.+)$'){$entries += [pscustomobject]@{Option=$Matches[1].ToLowerInvariant();Line=$line}}}
$report=[ordered]@{CollectedUtc=(Get-Date).ToUniversalTime().ToString("o");OptionCount=$entries.Count;RepeatedOptions=@($entries | Group-Object Option | Where-Object Count -gt 1 | Select-Object Name,Count);ProcessRunning=@(Get-Process -Name parametric,xtop -ErrorAction SilentlyContinue).Count}
$report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $OutputPath -Encoding UTF8
# Read-only diagnostics of configuration; repeated options require review, not automatic correction.
