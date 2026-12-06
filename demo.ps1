# Guided walkthrough for the demo video.
# Run from the project folder:  powershell -ExecutionPolicy Bypass -File demo.ps1
# Each step clears the screen, shows what it is about, runs, then waits for Enter.
# Needs Ollama running with qwen2.5vl:7b. Full-run replies are cached, so steps 3 and 4 replay in a second.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$Repo = "https://github.com/ninjuu19/analog-gauge-eval"

function Show-Step($num, $title, $lines) {
    if (-not $env:DEMO_TEST) { Clear-Host }
    Write-Host ""
    Write-Host "  STEP $num  $title" -ForegroundColor Cyan
    foreach ($l in $lines) { Write-Host "  $l" -ForegroundColor DarkGray }
    Write-Host ""
}
function Wait-Next { if ($env:DEMO_TEST) { return }; Write-Host ""; Read-Host "  Press Enter for the next step" | Out-Null }
function Open($p) { if (-not $env:DEMO_TEST) { Start-Process $p } }  # DEMO_TEST=1: no windows, no pauses
function Run($cmd) { Write-Host "  > $cmd" -ForegroundColor Yellow; Invoke-Expression $cmd }

# 1. A real gauge, read live
Show-Step 1 "Can a vision model read a real pressure gauge?" @("Real photo from Wikimedia Commons. True reading: 9 psi.")
Open "data\real\images\real_1d4247c088.jpg"
Run "python read_one.py data\real\images\real_1d4247c088.jpg --adapter ollama"
Wait-Next

# 2. Same dial, one change: the counterweight
Show-Step 2 "Why? Same synthetic dial, same value 92, only the needle changes" @("Left: plain needle.  Right: needle with a counterweight, like real gauges.")
Open "data\images\dial_0011_clean.png"
Open "data\images\dial_0011_counterweight.png"
Run "python read_one.py data\images\dial_0011_clean.png --adapter ollama"
Write-Host ""
Run "python read_one.py data\images\dial_0011_counterweight.png --adapter ollama"
Wait-Next

# 3. The full synthetic benchmark
Show-Step 3 "The full benchmark: 100 dials x 8 conditions = 800 images" @("Replies are replayed from the full run's cache (about 1.5 hours live).")
Open "data\previews\contact_sheet.png"
Run "python run_pipeline.py --adapter ollama --skip-generate"
Wait-Next

# 4. Real photos and comparison
Show-Step 4 "Does it hold on real hardware? 84 hand-checked photos" @("Scored as % of each gauge's span. Then every run joined into one table.")
Run "python run_real.py --adapter ollama"
Write-Host ""
Run "python compare.py"
Wait-Next

# 5. Proof the numbers are right
Show-Step 5 "Can the numbers be trusted?" @("55 unit tests, then the mutation check: 23 planted bugs, each must be caught.")
Run "python -m unittest discover -s tests"
Write-Host ""
Write-Host "  Mutation check (python validate.py, about 3 minutes; saved report):" -ForegroundColor Cyan
Get-Content "results\validation\mutation_report.md" | Select-String -Pattern "Mutation score|Unit tests" | ForEach-Object { Write-Host "  $($_.Line)" }
Wait-Next

# 6. Everything is public
Show-Step 6 "Everything is in the public repository" @($Repo, "Code, every raw model reply, reports, validation evidence.")
Open $Repo
Open "$Repo/blob/main/results/comparison.md"
Write-Host "  Done. Thank you." -ForegroundColor Green
Write-Host ""
