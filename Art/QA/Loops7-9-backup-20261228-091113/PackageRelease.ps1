param(
    [string]$Output = "Builds/Muc-ReleaseCandidate-Win64.zip"
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$source = Join-Path $root 'Build'
$outputPath = Join-Path $root $Output
$stage = Join-Path ([IO.Path]::GetTempPath()) ("MucRelease-" + [guid]::NewGuid().ToString('N'))
$excluded = @('Muc_BurstDebugInformation_DoNotShip', 'Muc_BackUpThisFolder_ButDontShipItWithYourGame')

if (!(Test-Path -LiteralPath (Join-Path $source 'Muc.exe'))) { throw 'Thiếu Build/Muc.exe' }
New-Item -ItemType Directory -Force -Path $stage | Out-Null
try {
    Get-ChildItem -LiteralPath $source -Force | Where-Object { $excluded -notcontains $_.Name } |
        Copy-Item -Destination $stage -Recurse -Force

    $docs = Join-Path $stage 'ReleaseDocs'
    New-Item -ItemType Directory -Force -Path $docs | Out-Null
    foreach ($file in 'README.md', 'EULA.md', 'Third-Party-Notices.md', 'ReleaseChecklist.md', 'PLAYTEST.md') {
        Copy-Item -LiteralPath (Join-Path $root $file) -Destination $docs -Force
    }
    Copy-Item -LiteralPath (Join-Path $root 'Art/QA/AssetLicenseManifest.csv') -Destination $docs -Force

    $outputDir = Split-Path -Parent $outputPath
    New-Item -ItemType Directory -Force -Path $outputDir | Out-Null
    if (Test-Path -LiteralPath $outputPath) { Remove-Item -LiteralPath $outputPath -Force }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::CreateFromDirectory($stage, $outputPath, [IO.Compression.CompressionLevel]::Optimal, $false)

    $zip = [IO.Compression.ZipFile]::OpenRead($outputPath)
    try {
        $names = @($zip.Entries | ForEach-Object FullName)
        foreach ($required in 'Muc.exe', 'Muc_Data/globalgamemanagers', 'Muc_Data/Managed/Assembly-CSharp.dll', 'ReleaseDocs/README.md') {
            if ($required -notin $names) { throw "Thiếu entry $required" }
        }
        foreach ($bad in $excluded) {
            if ($names | Where-Object { $_ -like "$bad/*" }) { throw "Còn entry dev $bad" }
        }
        $entryCount = $names.Count
    } finally { $zip.Dispose() }

    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $outputPath).Hash
    $manifest = [ordered]@{
        generatedUtc = [DateTime]::UtcNow.ToString('o')
        archive = (Resolve-Path $outputPath).Path
        bytes = (Get-Item -LiteralPath $outputPath).Length
        sha256 = $hash
        entries = $entryCount
        excluded = $excluded
        source = 'Build/Muc.exe'
    }
    $manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $root 'Art/QA/ReleaseManifest.json') -Encoding UTF8
    Write-Output ("RELEASE archive={0} bytes={1} entries={2} sha256={3}" -f $outputPath, $manifest.bytes, $entryCount, $hash)
}
finally {
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
