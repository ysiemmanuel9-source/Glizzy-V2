$root = Split-Path -Parent $PSScriptRoot
python (Join-Path $PSScriptRoot 'package_usdz.py')
