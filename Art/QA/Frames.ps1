param([switch]$Native1080)
$modeArgs=if($Native1080){'-native1080 -screen-width 1920 -screen-height 1080'}else{'-screen-width 1600 -screen-height 900'}
$folder=if($Native1080){'Native1080'}else{'Frames'}
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$dir=New-Item -ItemType Directory -Force "$PSScriptRoot/$folder"
$log=Join-Path $dir.FullName 'Player.log'
$env:ALLUSERSPROFILE=$env:ProgramData
$env:PUBLIC='C:\Users\Public'
$env:HOME=$env:USERPROFILE
$start=[DateTime]::UtcNow
$p=Start-Process -FilePath "$root/Build/Muc.exe" -ArgumentList "-batchmode -checkHome -frames -force-d3d11 $modeArgs -logFile `"$log`"" -WorkingDirectory $root -WindowStyle Hidden -PassThru
if (!$p.WaitForExit(300000)) {
    $p.Kill()
    throw 'Frame benchmark timeout'
}
$lines=Get-Content $log
$lines | Select-String '^MUC |Exception|failed|error' | ForEach-Object Line
if ($p.ExitCode -ne 0 -or ($lines -match 'Exception:|Rendering stopped|Shader error|Assertion failed|Assert failed') -or !($lines -match '^MUC GPU .*Direct3D11')) {throw "Frame benchmark failed ($($p.ExitCode))"}
if ($Native1080 -and (!($lines -match "^MUC GPU .* dynamic=False ") -or ($lines -match "^MUC frames .* rendered=1920x1080$").Count -ne 12)){throw "Native resolution not verified"}
if (!($lines -match '^MUC probe ok=True size=128 ')){throw "Room reflection missing"}
foreach ($minute in 420,1125,1260) {
    $shot=Get-Item -LiteralPath (Join-Path $dir.FullName "Light$minute.png")
    if ($shot.LastWriteTimeUtc -lt $start -or !$shot.Length -or !($lines -match "^MUC time $minute ")){throw "Missing light test $minute"}
}
foreach ($scene in 'Room','Street') {
    foreach ($mode in 'Original','Balanced') {
        foreach ($run in 1..3) {
            if (($lines -match "^MUC frames $scene $mode run=$run n=80 fps=[0-9.]+ p95_ms=[0-9.]+ ").Count -ne 1) {throw "Missing sample $scene $mode $run"}
        }
        $shot=Get-Item -LiteralPath (Join-Path $dir.FullName "$scene$mode.png")
        if ($shot.LastWriteTimeUtc -lt $start -or !$shot.Length) {throw "Missing screenshot $shot"}
    }
}
