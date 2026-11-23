param(
    [string]$Dotnet = "dotnet",
    [string]$Stryker = "dotnet-stryker",
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$replicates = Join-Path $repoRoot "results\reqtest-resttsllm-product-slice-20261012\replicates\temperature-0.2"
$bridge = Join-Path $PSScriptRoot "reqtest-product-bridge"
$env:REQTEST_PYTHON = $Python

foreach ($index in 1..5) {
    $run = Join-Path $replicates ("run-{0:D2}" -f $index)
    $test = Join-Path $run "test_reqtest_contract_products.py"
    if (-not (Test-Path $test)) { throw "Missing generated test: $test" }
    $destination = Join-Path $run "stryker"
    if (Test-Path (Join-Path $destination "mutation-report.json")) { continue }
    $env:REQTEST_TEST_FILE = $test
    Push-Location $bridge
    try {
        & $Dotnet test ProductBridge.csproj -p:NuGetAudit=false --logger ("trx;LogFileName=product-run-{0:D2}-reference.trx" -f $index)
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "ReqTest ProductService reference gate failed for run $index; preserving its log and skipping mutation scoring."
            continue
        }
        & $Stryker --config-file (Join-Path $bridge "stryker-config.json") --concurrency 2 --break-on-initial-test-failure
        if ($LASTEXITCODE -ne 0) { throw "Stryker failed for ReqTest run $index" }
        $latest = Get-ChildItem (Join-Path $bridge "StrykerOutput") -Directory | Sort-Object Name -Descending | Select-Object -First 1
        New-Item -ItemType Directory -Path $destination -Force | Out-Null
        Copy-Item -LiteralPath (Join-Path $latest.FullName "reports\mutation-report.json") -Destination (Join-Path $destination "mutation-report.json")
        Copy-Item -LiteralPath (Join-Path $bridge "TestResults\product-run-$('{0:D2}' -f $index)-reference.trx") -Destination (Join-Path $destination "reference.trx")
    }
    finally { Pop-Location }
}

Write-Output "Five ReqTest ProductService reference and mutation runs completed."
