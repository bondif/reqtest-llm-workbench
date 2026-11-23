param(
    [string]$Dotnet = "dotnet",
    [string]$Stryker = "dotnet-stryker",
    [string[]]$PublishedModels = @("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$datasetRoot = Join-Path $repoRoot "data\cache\resttsllm\projects\supermarket-api"
$configuration = @{
    "stryker-config" = @{
        "disable-mix-mutants" = $true
        "mutation-level" = "Advanced"
        "additional-timeout" = 5000
        "reporters" = @("progress", "html", "json")
        "mutate" = @("**/Services/ProductService.cs")
    }
} | ConvertTo-Json -Depth 5

foreach ($model in $PublishedModels) {
    if ($model -notin @("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")) {
        throw "Unsupported or reference-invalid published suite: $model"
    }
    $testDirectory = Join-Path $datasetRoot "supermarket-api-llm-$model\IntegrationTests"
    if (-not (Test-Path $testDirectory)) { throw "Missing test project: $testDirectory" }
    $configPath = Join-Path $testDirectory "stryker-product-config.json"
    Set-Content -LiteralPath $configPath -Value $configuration -Encoding utf8
    Push-Location $testDirectory
    try {
        & $Dotnet test IntegrationTests.csproj -p:NuGetAudit=false --logger "trx;LogFileName=$model-product-reference.trx"
        if ($LASTEXITCODE -ne 0) { throw "$model reference gate failed; do not score its suite" }
        & $Stryker --config-file $configPath --concurrency 2 --break-on-initial-test-failure
        if ($LASTEXITCODE -ne 0) { throw "Stryker failed for $model" }
    }
    finally { Pop-Location }
}
