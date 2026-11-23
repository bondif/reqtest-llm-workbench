param([Parameter(Mandatory=$true)][string]$DatasetRoot,[Parameter(Mandatory=$true)][string]$DotnetExe,[Parameter(Mandatory=$true)][string]$ArtifactsRoot)
$ErrorActionPreference = 'Stop'
$names = @('original','gpt','claude','deepseek','gemini','llama','maritaca','mixtral','qwen')
foreach ($name in $names) {
  $folder = if ($name -eq 'original') { 'supermarket-api-original' } else { "supermarket-api-llm-$name" }
  $project = Join-Path $DatasetRoot "$folder/IntegrationTests/IntegrationTests.csproj"
  if (!(Test-Path $project)) { throw "Missing project: $project" }
  & $DotnetExe test $project --artifacts-path $ArtifactsRoot --logger "trx;LogFileName=$name.trx" --verbosity quiet
  $exitCode = $LASTEXITCODE
  $trxPath = Join-Path (Split-Path $project) "TestResults/$name.trx"
  if (!(Test-Path $trxPath)) { throw "Missing TRX: $trxPath" }
  [xml]$trx = Get-Content -LiteralPath $trxPath -Raw
  $c = $trx.TestRun.ResultSummary.Counters
  [pscustomobject]@{suite=$name;total=[int]$c.total;passed=[int]$c.passed;failed=[int]$c.failed;notExecuted=[int]$c.notExecuted;exitCode=$exitCode;trx=$trxPath} | Format-List
  if ($exitCode -ne 0) { Write-Warning "$name has failures; inspect the TRX file." }
  if ([int]$c.total -eq 0) { Write-Warning "$name discovered zero tests; do not count exit 0 as a pass." }
}
