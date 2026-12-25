param(
    [ValidateRange(1, 16384)][int]$Width = 1920,
    [ValidateRange(1, 179)][double]$HorizontalFov = 95,
    [double[]]$Distances = @(5, 10, 20, 30, 40)
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$file = Join-Path $PSScriptRoot '..\SourceArt\Scout\T_Scout.png'
$atlas = [Drawing.Bitmap]::new($file)
$heights = @()
$bottoms = @()
try {
    if ($atlas.Width -ne 384 -or $atlas.Height -ne 288) {
        throw 'Expected eight views and six poses of 48 x 48 pixels.'
    }
    foreach ($row in 0..5) {
        foreach ($view in 0..7) {
            $occupied = @(foreach ($y in 0..47) {
                foreach ($x in 0..47) {
                    if ($atlas.GetPixel(48 * $view + $x, 48 * $row + $y).A -ge 128) {
                        $y
                        break
                    }
                }
            })
            if (!$occupied.Count) { throw "Empty pose at row $row, view $view" }
            $heights += $occupied[-1] - $occupied[0] + 1
            $bottoms += 47 - $occupied[-1]
        }
    }
} finally {
    $atlas.Dispose()
}

$height = $heights | Measure-Object -Minimum -Maximum
$margin = $bottoms | Measure-Object -Minimum -Maximum
$focal = $Width / (2 * [Math]::Tan($HorizontalFov * [Math]::PI / 360))
foreach ($distance in $Distances) {
    if (!($distance -gt 0) -or [double]::IsInfinity($distance)) { throw 'Expected positive finite distances.' }
    $scale = $focal / ($distance * 100 * 0.32)
    [pscustomobject]@{
        DistanceMetres = $distance
        PixelsPerTexel = [Math]::Round($scale, 3)
        MinHeightPixels = [Math]::Round($scale * $height.Minimum, 1)
        MaxHeightPixels = [Math]::Round($scale * $height.Maximum, 1)
        MinBottomRows = $margin.Minimum
        MaxBottomRows = $margin.Maximum
    }
}
