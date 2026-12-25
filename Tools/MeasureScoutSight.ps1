param([Parameter(Mandatory)][string]$Log)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$lines = Get-Content -LiteralPath $Log
if (!($lines -match 'Result=\{Success\}.*ProjectWild\.Forest\.ScoutSight')) {
    throw 'Expected a successful ScoutSight run.'
}
$shots = @(foreach ($line in $lines) {
    if ($line -match 'Tracing Screenshot "(ScreenShot\d+)" taken with size: 1920 x 1080') {
        Join-Path $PSScriptRoot "../Saved/Screenshots/WindowsEditor/$($Matches[1]).png"
    }
})
$ranges = @(foreach ($line in $lines) {
    if ($line -match 'Scout range (\d+) m,') { [int]$Matches[1] }
})
if ($ranges.Count -ne 13 -or $shots.Count -ne 2 * $ranges.Count) {
    throw 'Expected thirteen pairs of 1080p captures.'
}
for ($i = 0; $i -lt $ranges.Count; ++$i) {
    $a = $b = $null
    try {
        $a = [Drawing.Bitmap]::new($shots[2 * $i])
        $b = [Drawing.Bitmap]::new($shots[2 * $i + 1])
        $radius = [Math]::Ceiling(660 / $ranges[$i])
        $counts = @(0, 0)
        foreach ($zone in 0, 1) {
            $cx = 960 + $zone * (2 * $radius + 4)
            for ($x = $cx - $radius; $x -lt $cx + $radius; ++$x) {
                for ($y = 540 - $radius; $y -lt 540 + $radius; ++$y) {
                    $p = $a.GetPixel($x, $y)
                    $q = $b.GetPixel($x, $y)
                    if ([Math]::Abs([int]$p.R - $q.R) -ge 40 -or
                        [Math]::Abs([int]$p.G - $q.G) -ge 40 -or
                        [Math]::Abs([int]$p.B - $q.B) -ge 40) {
                        ++$counts[$zone]
                    }
                }
            }
        }
        [pscustomobject]@{
            Metres = $ranges[$i]
            Area = 4 * $radius * $radius
            Centre = $counts[0]
            Control = $counts[1]
        }
    } finally {
        if ($a) { $a.Dispose() }
        if ($b) { $b.Dispose() }
    }
}
