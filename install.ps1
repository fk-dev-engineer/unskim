# Install on native Windows using Windows PowerShell 5.1 or PowerShell 7.
param(
    [string]$Zip,
    [string]$Checksum
)
$ErrorActionPreference = 'Stop'
$version = '2.0.1'
$asset = "Unskim-$version.zip"
$release = "https://github.com/fk-dev-engineer/unskim/releases/download/v$version"
$installHome = if ($env:UNSKIM_INSTALL_HOME) { $env:UNSKIM_INSTALL_HOME } else { $HOME }
$skills = Join-Path $installHome '.agents/skills'
$dest = Join-Path $skills 'unskim'
if (Get-Item -Force -LiteralPath $dest -ErrorAction SilentlyContinue) {
    throw "An Unskim installation already exists at $dest. See the update instructions."
}
if ([bool]$Zip -ne [bool]$Checksum) {
    throw 'Supply both a local ZIP and checksum file, or neither.'
}

$tempDir = Join-Path ([IO.Path]::GetTempPath()) ("unskim-" + [guid]::NewGuid())
$null = New-Item -ItemType Directory -Path $tempDir
try {
    $localZip = Join-Path $tempDir $asset
    $localChecksum = Join-Path $tempDir "$asset.sha256"
    if ($Zip) {
        Copy-Item -LiteralPath $Zip -Destination $localZip
        Copy-Item -LiteralPath $Checksum -Destination $localChecksum
    } else {
        Invoke-WebRequest -UseBasicParsing -Uri "$release/$asset" -OutFile $localZip
        Invoke-WebRequest -UseBasicParsing -Uri "$release/$asset.sha256" -OutFile $localChecksum
    }
    $expected = ((Get-Content -LiteralPath $localChecksum -TotalCount 1) -split '\s+')[0]
    $sha = [Security.Cryptography.SHA256]::Create()
    $stream = [IO.File]::OpenRead($localZip)
    try {
        $actual = [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '')
    } finally {
        $stream.Dispose()
        $sha.Dispose()
    }
    if ($expected -notmatch '^[a-fA-F0-9]{64}$' -or $expected -ine $actual) {
        throw 'ZIP checksum does not match.'
    }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $stage = Join-Path $tempDir 'runtime'
    $null = New-Item -ItemType Directory -Path $stage
    $runtime = @(
        'SKILL.md', 'VERSION', 'LICENSE', 'requirements.txt', 'requirements-transcription.txt',
        'agents/openai.yaml', 'scripts/watch.py', 'scripts/window.py', 'scripts/check_install.py',
        'references/retrieval.md', 'references/windows.md', 'references/reasoning.md', 'references/teaching.md'
    )
    $archive = [IO.Compression.ZipFile]::OpenRead($localZip)
    try {
        foreach ($file in $runtime) {
            $entry = $archive.GetEntry("unskim/$file")
            if ($null -eq $entry -or $entry.Length -eq 0) { throw "Missing or empty archive file: $file" }
            $target = Join-Path $stage $file
            $null = New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $target)
        }
        # The published 2.0.1 asset predates the acquisition module.
        if ((Get-Content -LiteralPath (Join-Path $stage 'SKILL.md') -Raw) -match '(?m)^  acquisition: "1"\r?$') {
            $entry = $archive.GetEntry('unskim/scripts/acquire.py')
            if ($null -eq $entry -or $entry.Length -eq 0) { throw 'Missing or empty acquisition module.' }
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, (Join-Path $stage 'scripts/acquire.py'))
        }
        if ((Get-Content -LiteralPath (Join-Path $stage 'SKILL.md') -Raw) -match '(?m)^  tiktok_embed: "1"\r?$') {
            $entry = $archive.GetEntry('unskim/scripts/tiktok-embed.cjs')
            if ($null -eq $entry -or $entry.Length -eq 0) { throw 'Missing or empty TikTok adapter.' }
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, (Join-Path $stage 'scripts/tiktok-embed.cjs'))
        }
    } finally {
        $archive.Dispose()
    }
    if ((Get-Content -LiteralPath (Join-Path $stage 'VERSION') -Raw).Trim() -ne $version -or
        (Get-Content -LiteralPath (Join-Path $stage 'SKILL.md') -Raw) -notmatch '(?m)^name: unskim\r?$') {
        throw 'Unexpected release version or skill identifier.'
    }
    $null = New-Item -ItemType Directory -Path $skills -Force
    $null = New-Item -ItemType Directory -Path $dest
    Copy-Item -LiteralPath @((Get-ChildItem -Force -LiteralPath $stage).FullName) -Destination $dest -Recurse
    Write-Output "Installed Unskim $version at $dest"
    Write-Output 'Open a fresh Codex session and select $unskim.'
} finally {
    Remove-Item -LiteralPath $tempDir -Recurse -Force
}
