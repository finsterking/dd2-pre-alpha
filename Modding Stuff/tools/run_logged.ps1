# Run a command and keep every line it prints in output\job_logs\<label>_<time>.log, so DD2 Job Status shows the same lines the
# terminal shows (user 2026-12-10: "it dont show what u see").
#   & 'I:\Dear Days 2 Modded\Modding Stuff\tools\run_logged.ps1' kaleb-pack powershell -NoProfile -ExecutionPolicy Bypass -File X.ps1
param([Parameter(Mandatory = $true)][string]$Label, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Command)
$dir = 'I:\Dear Days 2 Modded\Modding Stuff\output\job_logs'
New-Item -ItemType Directory -Force $dir | Out-Null
$log = Join-Path $dir ('{0}_{1}.log' -f $Label, (Get-Date -Format 'yyyyMMdd_HHmmss'))
"$(Get-Date -Format s) START $Label : $($Command -join ' ')" | Set-Content -LiteralPath $log -Encoding utf8
$rest = @($Command | Select-Object -Skip 1)
& $Command[0] @rest *>&1 | ForEach-Object { $line = "$_"; Add-Content -LiteralPath $log -Value $line -Encoding utf8; $line }
$rc = $LASTEXITCODE
"$(Get-Date -Format s) END $Label rc=$rc" | Add-Content -LiteralPath $log -Encoding utf8
exit $rc
