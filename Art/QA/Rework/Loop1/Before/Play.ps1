param([ValidateRange(1,15)][int]$Round=15,[ValidateSet('cat','care','day','full')][string]$Case='full')
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$dir=New-Item -ItemType Directory -Force "$PSScriptRoot/R$Round/$Case"
$log=Join-Path $dir.FullName 'Player.log'
$env:ALLUSERSPROFILE=$env:ProgramData
$env:PUBLIC='C:\Users\Public'
$env:HOME=$env:USERPROFILE
$started=[datetime]::UtcNow
$p=Start-Process -FilePath "$root/Build/Muc.exe" -ArgumentList "-batchmode -checkHome -force-d3d11 -screen-width 1600 -screen-height 900 -r$Round -$Case -logFile `"$log`"" -WorkingDirectory $root -WindowStyle Hidden -PassThru
if (!$p.WaitForExit(460000)) {
    $p.Kill()
    throw "Hết thời gian kiểm thử R$Round $Case"
}
if ($Round -eq 15 -and $Case -eq 'full' -and (Get-Item -LiteralPath $log).LastWriteTimeUtc -lt $started) {throw 'Player.log không thuộc lượt chạy này'}
$lines=Get-Content $log
$lines | Select-String 'MUC |Exception|failed|error' | ForEach-Object Line
if ($p.ExitCode -ne 0 -or !($lines -match 'MUC routine True') -or ($lines -match 'Exception:|Rendering stopped|Shader error|Assertion failed|Assert failed')) {throw "QA R$Round $Case ($($p.ExitCode))"}
if ($Round -in 8,14,15 -and $Case -eq 'full') {
    $steps=$lines -match '^MUC committed='
    if ($steps.Count -ne 22 -or $steps[-1] -ne 'MUC committed=5 day=3 morning=True flags=0 clock=420') {throw 'Lịch hai ngày chưa hoàn tất'}
    foreach ($shot in 'Watch','Action10','ClockAfterWatering','Remote','Action9','Clock') {
        if (!(Test-Path -LiteralPath (Join-Path $dir.FullName "$shot.png") -PathType Leaf)) {throw "Thiếu ảnh $shot"}
    }
}
if ($Round -ge 11 -and $Case -eq 'full') {
    if (!($lines -match 'MUC outside=False id=21 VND=3000') -or ($lines -match 'MUC outside=').Count -ne 5) {throw "Chuyến đi mua sắm chưa hoàn tất"}
}
if ($Round -ge 14 -and $Case -eq 'full') {
    foreach ($event in 'recall','room 12','room 13','room 14','room 15','room 16','bowl camera','moved aside') {
        if (!($lines -match "^MUC $event ")) {throw "Thiếu kiểm tra $event"}
    }
    foreach ($event in 'eat','drink') {
        if (($lines -match "^MUC $event ").Count -ne 2) {throw "Thiếu kiểm tra $event trong hai ngày"}
    }
}
if ($Round -eq 15 -and $Case -eq 'full') {
    $required=@(
        'Press1','Press5','Lobby1','Lobby5','Hop','Roam','Play','Walk','Paw','Bath','Ball','BowlPaw'
        'Room12','Room13','Room14','Room15','Room16','Street','Park','HomeDoor','Store','Shop22','Shop23','Shop24','Shop25'
        'Watch','Action0','Action1','Action2','Action3','Action4','Action7','Action8','Action9','Action10','ClockAfterWatering'
        'Bounce','Ripple','Sift','Bin','Eat','Drink','Remote','Evening','Night','Morning','Nap','Aquarium','Setup','Tower','Photo','Clock'
    )
    foreach ($shot in $required) {
        if (!(Test-Path -LiteralPath (Join-Path $dir.FullName "$shot.png") -PathType Leaf)) {throw "Thiếu ảnh $shot"}
        $image=Get-Item -LiteralPath (Join-Path $dir.FullName "$shot.png")
        if (!$image.Length -or $image.LastWriteTimeUtc -lt $started) {throw "Ảnh cũ hoặc rỗng $shot"}
    }
    if (!($lines -match 'MUC roam .*awake=True sleeping=False')) {throw 'Mực chưa thức dậy'}
    foreach ($entry in 'MUC care effect=1 action=17 cleanup=True','MUC care effect=2 action=18 cleanup=True','MUC care bath+ball','MUC purchases 26+27 duplicates=False VND=24000 salmon=1 cushion=True') {
        if ($lines -notcontains $entry) {throw "Thiếu log $entry"}
    }
}

