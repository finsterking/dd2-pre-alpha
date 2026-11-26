# PR05 build + vgsim check under the heavy lane (heavy.lock, capped 6 GB). Usage: & .\run_build.ps1 VERSION [build|vgsim|all]
param([string]$Version = "0.1.0", [string]$Only = "build")
$lock = "C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\heavy.lock"
while (Test-Path $lock) { Write-Host "heavy.lock held: $(Get-Content $lock)"; Start-Sleep 30 }
"pr05-promos: run_set pr05_vintage_promos $Version $Only $(Get-Date -Format s)" | Set-Content -Encoding utf8 $lock
try {
    Set-Location "I:\Dear Days 2 Modded\Modding Stuff\tools\mod_pipeline"
    $args2 = @("run_set.py", "pr05_vintage_promos", $Version)
    if ($Only -ne "all") { $args2 += @("--only", $Only) }
    python -X utf8 ..\capped.py --mb 6000 -- python -E -X utf8 @args2
} finally { Remove-Item $lock -ErrorAction SilentlyContinue }
