$root = Split-Path -Parent $PSScriptRoot
$src = Join-Path $root 'ThreeOneOSFive\glizzy_character.usda'
$dst = Join-Path $root 'ThreeOneOSFive\glizzy_character.usdz'
Add-Type -AssemblyName System.IO.Compression
if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Force }
$fs = [IO.File]::Open($dst, [IO.FileMode]::CreateNew)
$zip = [IO.Compression.ZipArchive]::new($fs, [IO.Compression.ZipArchiveMode]::Create, $false)
$files = Get-ChildItem (Join-Path $root 'ThreeOneOSFive') -Recurse -File | Where-Object { $_.Name -in @('glizzy_character.usda') -or $_.DirectoryName -like '*\textures' }
foreach ($file in $files) {
    $relative = $file.FullName.Substring((Join-Path $root 'ThreeOneOSFive').Length + 1).Replace('\', '/')
    $entry = $zip.CreateEntry($relative, [IO.Compression.CompressionLevel]::NoCompression)
    $input = [IO.File]::OpenRead($file.FullName)
    $output = $entry.Open()
    $input.CopyTo($output)
    $output.Dispose()
    $input.Dispose()
}
$zip.Dispose()
$fs.Dispose()
Write-Output "USDZ_EXPORT $dst"
