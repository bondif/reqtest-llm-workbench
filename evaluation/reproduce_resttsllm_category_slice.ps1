param(
    [string]$Dotnet = "dotnet",
    [string]$Stryker = "dotnet-stryker",
    [string]$Python = "python",
    [switch]$SkipPublishedSuites,
    [string[]]$PublishedModels = @("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$resultRoot = Join-Path $repoRoot "results\reqtest-resttsllm-category-slice-20261012"
$datasetRoot = Join-Path $repoRoot "data\cache\resttsllm\projects\supermarket-api"
$models = $PublishedModels
$mutatorConfig = @{
    "stryker-config" = @{
        "disable-mix-mutants" = $true
        "mutation-level" = "Advanced"
        "additional-timeout" = 5000
        "reporters" = @("progress", "html", "json")
        "mutate" = @("**/Services/CategoryService.cs")
    }
} | ConvertTo-Json -Depth 5

if (-not $SkipPublishedSuites) {
    foreach ($model in $models) {
        if ($model -notin @("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")) {
            throw "Unsupported or reference-invalid published suite: $model"
        }
        $testDirectory = Join-Path $datasetRoot "supermarket-api-llm-$model\IntegrationTests"
        if (-not (Test-Path $testDirectory)) { throw "Missing RestTSLLM test project: $testDirectory" }
        $configPath = Join-Path $testDirectory "stryker-category-config.json"
        Set-Content -LiteralPath $configPath -Value $mutatorConfig -Encoding utf8
        Push-Location $testDirectory
        try {
            & $Dotnet test IntegrationTests.csproj --logger "trx;LogFileName=$model-category-reference.trx" -p:NuGetAudit=false
            if ($LASTEXITCODE -ne 0) { throw "$model reference gate failed; do not interpret its mutation score" }
            & $Stryker --config-file $configPath --concurrency 2 --break-on-initial-test-failure
            if ($LASTEXITCODE -ne 0) { throw "Stryker failed for $model" }
        }
        finally { Pop-Location }
    }
}

$bridgeDirectory = Join-Path $PSScriptRoot "reqtest-category-bridge"
$generatedTest = Join-Path $resultRoot "raw\reqtest\test_reqtest_contract_categories.py"
if (-not (Test-Path $generatedTest)) { throw "Missing frozen ReqTest output: $generatedTest" }
$env:REQTEST_TEST_FILE = $generatedTest
$env:REQTEST_PYTHON = $Python
Push-Location $bridgeDirectory
try {
    & $Dotnet test CategoryBridge.csproj --logger "trx;LogFileName=reqtest-category-reference.trx" -p:NuGetAudit=false
    if ($LASTEXITCODE -ne 0) { throw "ReqTest reference gate failed; do not run mutation scoring" }
    & $Stryker --config-file stryker-config.json --concurrency 2 --break-on-initial-test-failure
    if ($LASTEXITCODE -ne 0) { throw "Stryker failed for ReqTest" }
}
finally { Pop-Location }

Write-Output "Reproduction runs completed. Original evidence in $resultRoot\raw is preserved."
