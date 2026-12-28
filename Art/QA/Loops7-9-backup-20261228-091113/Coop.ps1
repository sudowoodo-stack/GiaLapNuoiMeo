$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$dir=New-Item -ItemType Directory -Force "$PSScriptRoot/Coop"
$env:ALLUSERSPROFILE=$env:ProgramData
$env:PUBLIC='C:\Users\Public'
$env:HOME=$env:USERPROFILE
$previous=$env:MUC_TEST_CODE
$env:MUC_TEST_CODE=[guid]::NewGuid().ToString('N')
$players=@()
function Start-MucTestPlayer([string]$name,[string]$role) {
    $log=Join-Path $dir.FullName "$name.log"
    $proc=Start-Process -FilePath "$root/Build/Muc.exe" -ArgumentList "-batchmode -checkHome -pairTest $role -force-d3d11 -screen-width 1280 -screen-height 720 -logFile `"$log`"" -WorkingDirectory $root -WindowStyle Hidden -PassThru
    return $proc
}
try {
    $players+=Start-MucTestPlayer 'An' '-hostTest'
    $timer=[Diagnostics.Stopwatch]::StartNew()
    do {
        Start-Sleep -Milliseconds 300
        if ($timer.Elapsed.TotalSeconds -gt 60 -or $players[0].HasExited) {throw 'Chủ phòng không khởi động được'}
    } until ((Test-Path "$dir/An.log") -and (Select-String -LiteralPath "$dir/An.log" -Pattern "^PAIR listening $($players[0].Id)$" -Quiet))
    $players+=Start-MucTestPlayer 'Linh' '-guestTest'
    foreach($proc in $players){
        if (!$proc.WaitForExit(150000)) {throw 'Hết thời gian kiểm tra co-op'}
    }
    foreach($name in 'An','Linh'){
        $lines=Get-Content "$dir/$name.log"
        $lines | Select-String 'PAIR |Exception|failed|error' | ForEach-Object Line
        foreach($step in 'asleep','awake','airborne','landed','evening restored','shared care','shared meal','home'){
            if(!($lines -match "^PAIR $name $step$")){throw "Thiếu kiểm tra $step ở $name"}
        }
        if (!($lines -match "^PAIR passed $name") -or ($lines -match 'Exception:|Rendering stopped|Shader error|Assertion failed|Assert failed|PAIR failed')) {throw "Co-op lỗi ở $name"}
    }
    if (!(Select-String -LiteralPath "$dir/An.log" -Pattern '^PAIR rejected 2' -Quiet)) {throw 'Thiếu kiểm tra tranh chấp thao tác'}
    foreach($proc in $players){if ($proc.ExitCode -ne 0) {throw "Co-op exit $($proc.ExitCode)"}}
} finally {
    foreach($proc in $players){if (!$proc.HasExited) {$proc.Kill()}}
    $env:MUC_TEST_CODE=$previous
}
