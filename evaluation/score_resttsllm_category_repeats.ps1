param(
    [string]$Dotnet = "dotnet",
    [string]$Stryker = "dotnet-stryker",
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$replicateRoot = Join-Path $repoRoot "results\reqtest-resttsllm-category-slice-20261012\replicates\temperature-0.2"
$bridgeDirectory = Join-Path $PSScriptRoot "reqtest-category-bridge"
$project = Join-Path $bridgeDirectory "CategoryBridge.csproj"
$outcomes = @()

for ($index = 1; $index -le 5; $index++) {
    $runDirectory = Join-Path $replicateRoot ("run-{0:D2}" -f $index)
    $metadataPath = Join-Path $runDirectory "metadata.json"
    $testFile = Join-Path $runDirectory "test_reqtest_contract_categories.py"
    $metadata = Get-Content -LiteralPath $metadataPath -Raw | ConvertFrom-Json
    if ($metadata.status -ne "generated" -or -not (Test-Path $testFile)) {
        $metadata | Add-Member -NotePropertyName "reference_valid" -NotePropertyValue $false -Force
        $metadata | Add-Member -NotePropertyName "mutation" -NotePropertyValue $null -Force
        $metadata | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $metadataPath -Encoding utf8
        $outcomes += $metadata
        continue
    }

    & $Python -c "import ast,pathlib,sys; ast.parse(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))" $testFile
    if ($LASTEXITCODE -ne 0) {
        $metadata | Add-Member -NotePropertyName "reference_valid" -NotePropertyValue $false -Force
        $metadata | Add-Member -NotePropertyName "reference_error" -NotePropertyValue "Python syntax check failed" -Force
        $metadata | Add-Member -NotePropertyName "mutation" -NotePropertyValue $null -Force
        $metadata | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $metadataPath -Encoding utf8
        $outcomes += $metadata
        continue
    }

    $env:REQTEST_TEST_FILE = $testFile
    $env:REQTEST_PYTHON = $Python
    $trxName = "run-{0:D2}-reference.trx" -f $index
    Push-Location $bridgeDirectory
    try {
        & $Dotnet test $project --no-restore -p:NuGetAudit=false --logger "trx;LogFileName=$trxName"
        $referenceExit = $LASTEXITCODE
    }
    finally { Pop-Location }

    $trxPath = Join-Path $bridgeDirectory "TestResults\$trxName"
    $trx = [xml](Get-Content -LiteralPath $trxPath -Raw)
    $counter = $trx.TestRun.ResultSummary.Counters
    $reference = @{
        total = [int]$counter.total
        passed = [int]$counter.passed
        failed = [int]$counter.failed
        notExecuted = [int]$counter.notExecuted
        exitCode = $referenceExit
    }
    Copy-Item -LiteralPath $trxPath -Destination (Join-Path $runDirectory "reference.trx") -Force
    $isValid = $referenceExit -eq 0 -and $reference.total -gt 0 -and $reference.failed -eq 0
    $metadata | Add-Member -NotePropertyName "reference_gate" -NotePropertyValue $reference -Force
    $metadata | Add-Member -NotePropertyName "reference_valid" -NotePropertyValue $isValid -Force

    if ($isValid) {
        $started = Get-Date
        $logPath = Join-Path $runDirectory "stryker.log"
        Push-Location $bridgeDirectory
        try {
            & $Stryker --config-file "stryker-config.json" --concurrency 2 --break-on-initial-test-failure *>&1 |
                Tee-Object -FilePath $logPath
            $strykerExit = $LASTEXITCODE
        }
        finally { Pop-Location }
        if ($strykerExit -ne 0) { throw "Stryker failed for replicate $index; see $logPath" }

        $reportFile = Get-ChildItem -LiteralPath (Join-Path $bridgeDirectory "StrykerOutput") -Recurse -Filter "mutation-report.json" |
            Where-Object { $_.LastWriteTime -ge $started } |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $reportFile) { throw "No fresh Stryker report found for replicate $index" }
        $reportCopy = Join-Path $runDirectory "mutation-report.json"
        Copy-Item -LiteralPath $reportFile.FullName -Destination $reportCopy -Force
        $report = Get-Content -LiteralPath $reportCopy -Raw | ConvertFrom-Json
        $target = $report.files.PSObject.Properties |
            Where-Object { $_.Name.EndsWith("\CategoryService.cs") -or $_.Name.EndsWith("/CategoryService.cs") } |
            Select-Object -First 1
        $mutants = @($target.Value.mutants)
        $ignored = @($mutants | Where-Object status -eq "Ignored")
        $eligible = @($mutants | Where-Object status -ne "Ignored")
        $killed = @($eligible | Where-Object status -eq "Killed").Count
        $survived = @($eligible | Where-Object status -eq "Survived").Count
        $uncovered = @($eligible | Where-Object status -eq "NoCoverage").Count
        if ($eligible.Count -ne 20 -or $killed + $survived + $uncovered -ne 20) {
            throw "Replicate $index mutant denominator/status mismatch: eligible=$($eligible.Count)"
        }
        $mutation = @{
            killed = $killed
            survived = $survived
            no_coverage = $uncovered
            excluded_block_overlap = $ignored.Count
            denominator = $eligible.Count
            score_percent = 100.0 * $killed / $eligible.Count
            killed_mutant_ids = @($eligible | Where-Object status -eq "Killed" | ForEach-Object { [string]$_.id } | Sort-Object { [int]$_ })
            survived_mutant_ids = @($eligible | Where-Object status -eq "Survived" | ForEach-Object { [string]$_.id } | Sort-Object { [int]$_ })
            uncovered_mutant_ids = @($eligible | Where-Object status -eq "NoCoverage" | ForEach-Object { [string]$_.id } | Sort-Object { [int]$_ })
            report_sha256 = (Get-FileHash -LiteralPath $reportCopy -Algorithm SHA256).Hash.ToLowerInvariant()
        }
        $metadata | Add-Member -NotePropertyName "mutation" -NotePropertyValue $mutation -Force
    }
    else {
        $metadata | Add-Member -NotePropertyName "mutation" -NotePropertyValue $null -Force
    }

    $metadata | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $metadataPath -Encoding utf8
    $outcomes += $metadata
    Write-Output ("run={0} referenceValid={1} killed={2}" -f $index, $isValid, $(if ($metadata.mutation) { $metadata.mutation.killed } else { "NA" }))
}

$scores = @($outcomes | Where-Object { $_.reference_valid -and $_.mutation } | ForEach-Object { [double]$_.mutation.score_percent } | Sort-Object)
$median = $null
$range = $null
if ($scores.Count -gt 0) {
    $middle = [int][Math]::Floor($scores.Count / 2)
    $median = if ($scores.Count % 2) { $scores[$middle] } else { ($scores[$middle - 1] + $scores[$middle]) / 2 }
    $range = @($scores[0], $scores[-1])
}
$summary = @{
    protocol = "RESTTSLLM_CATEGORY_REPLICATION_PROTOCOL_2026-10-12.md"
    temperature = 0.2
    requested_replicates = 5
    generation_valid = @($outcomes | Where-Object status -eq "generated").Count
    reference_valid = @($outcomes | Where-Object reference_valid).Count
    mutation_scored = $scores.Count
    scores_percent = $scores
    median_score_percent = $median
    score_range_percent = $range
    actual_inference_cost_usd = [Math]::Round((@($outcomes | Measure-Object -Property actual_cost_usd -Sum).Sum), 10)
    outcome_manifest = @($outcomes | ForEach-Object {
        @{ replicate = $_.replicate; status = $_.status; cost_usd = $_.actual_cost_usd; reference_valid = $_.reference_valid; mutation = $_.mutation }
    })
}
$summaryPath = Join-Path $replicateRoot "summary.json"
$summary | ConvertTo-Json -Depth 15 | Set-Content -LiteralPath $summaryPath -Encoding utf8
Get-Content -LiteralPath $summaryPath -Raw
