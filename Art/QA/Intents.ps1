$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$log=Join-Path $PSScriptRoot 'Intents.log'
$env:ALLUSERSPROFILE=$env:ProgramData
$env:PUBLIC='C:\Users\Public'
$env:HOME=$env:USERPROFILE
$start=[datetime]::UtcNow
$player=Start-Process -FilePath "$root/Build/Muc.exe" -WorkingDirectory $root -WindowStyle Hidden -PassThru -ArgumentList "-batchmode -checkHome -intents -force-d3d11 -logFile `"$log`""
if (!$player.WaitForExit(300000)) {
    $player.Kill()
    throw 'Hết thời gian kiểm thử ba lộ trình'
}
if ((Get-Item -LiteralPath $log).LastWriteTimeUtc -lt $start) {throw 'Log cũ'}
$lines=Get-Content -LiteralPath $log
$lines | Select-String 'MUC |Exception|failed|error' | ForEach-Object Line
if ($player.ExitCode -ne 0 -or $lines -notcontains 'MUC intents True' -or
    ($lines -match 'Exception:|Rendering stopped|Shader error|Assertion failed|Assert failed')) {throw "QA intents ($($player.ExitCode))"}
foreach ($route in 'care','neglect','early') {
    if (!($lines -match "^MUC result=$route .* save=True$")) {throw "Thiếu kết quả $route"}
}
