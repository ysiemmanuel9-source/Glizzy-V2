$root = Split-Path -Parent $PSScriptRoot
$src = Join-Path $root 'ThreeOneOSFive\glizzy_character.usda'
$dst = Join-Path $root 'ThreeOneOSFive\glizzy_character.usdz'
Add-Type -AssemblyName System.IO.Compression
if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Force }
$fs = [IO.File]::Open($dst, [IO.FileMode]::CreateNew)
$zip = [IO.Compression.ZipArchive]::new($fs, [IO.Compression.ZipArchiveMode]::Create, $false)
$entry = $zip.CreateEntry('glizzy_character.usda', [IO.Compression.CompressionLevel]::NoCompression)
$input = [IO.File]::OpenRead($src)
$output = $entry.Open()
$input.CopyTo($output)
$output.Dispose()
$input.Dispose()
$zip.Dispose()
$fs.Dispose()
Write-Output "USDZ_EXPORT $dst"
