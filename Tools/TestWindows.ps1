param(
    [Parameter(Mandatory)]
    [string]$Package,
    [ValidateSet('Movement', 'Directions', 'Forest', 'Keyboard', 'Gamepad')]
    [string]$Test = 'Movement',
    [ValidateRange(1, 30)]
    [int]$Loops = 6
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Package).Path
$game = Join-Path $root 'ProjectWild\Binaries\Win64\ProjectWild.exe'
if (-not (Test-Path -LiteralPath $game -PathType Leaf)) {
    throw "Missing Development executable in $root"
}

$profile = $Test -in 'Keyboard', 'Gamepad'
$map = 'L_Amberwood'
$name = 'ProjectWild.Forest.Traverse'
$options = ''
switch ($Test) {
    'Movement' {
        $map = 'L_Movement'
        $name = 'ProjectWild.Player.Movement'
    }
    'Directions' {
        $map = 'L_Directions'
        $name = 'ProjectWild.Sprites.Orbit'
    }
    'Forest' { $options = '-ForestReturn -CaptureForest' }
    'Keyboard' { $options = "-ProfileForest -ForestReturn -ForestLoops=$Loops" }
    'Gamepad' { $options = "-ProfileForest -ForestReturn -ForestLoops=$Loops -ForestPad" }
}

$folder = Join-Path $root 'ProjectWild\Saved'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$log = Join-Path $folder "Logs\Test-$Test-$stamp.log"
$csv = Join-Path $folder 'Profiling\CSV'
$existing = @()
if ($profile -and (Test-Path -LiteralPath $csv)) {
    $existing = @(Get-ChildItem -LiteralPath $csv -Filter '*.csv' -File).FullName
}
$route = if ($Test -eq 'Movement') { '' } else { "/Game/ProjectWild/Maps/$map" }
$arguments = @(
    $route
    '-windowed -ResX=1920 -ResY=1080 -NoVSync -NoScreenMessages -nosound -nosplash -unattended -NoSaveConfig'
    "-ExecCmds=`"r.ScreenPercentage,Automation RunTests $name`""
    '-TestExit="Automation Test Queue Empty"'
    "-abslog=`"$log`""
    $options
)
Write-Output "$Test -> $log"
$process = Start-Process -FilePath $game -WorkingDirectory $root -ArgumentList ($arguments -join ' ') -WindowStyle Hidden -PassThru
$timeout = if ($profile) { 90 + 45 * $Loops } else { 120 }
if (-not $process.WaitForExit($timeout * 1000)) {
    throw "Test timed out. Check process $($process.Id) and $log"
}
if ($process.ExitCode -ne 0) {
    throw "Game exited with $($process.ExitCode). Check $log"
}
$content = Get-Content -LiteralPath $log -Raw
if ($content -notmatch ('Test Completed\. Result=\{Success\}.*Path=\{' + [regex]::Escape($name) + '\}') -or
    $content -notmatch ('Bringing World .*' + $map + '.*up for play')) {
    throw "Missing expected map or test success in $log"
}
Write-Output "$map $name OK"
if ($profile) {
    if ($content -notmatch 'Forest viewport: 1920 x 1080' -or $content -notmatch 'r\.ScreenPercentage = "100(\.0+)?"') {
        throw "Unexpected resolution in $log"
    }
    $captures = @(Get-ChildItem -LiteralPath $csv -Filter '*.csv' -File | Where-Object { $_.FullName -notin $existing })
    if ($captures.Count -ne 1) {
        throw "Expected a single new capture in $csv"
    }
    Write-Output $captures[0].FullName
    $json = & py -3 (Join-Path $PSScriptRoot 'AnalyzeForest.py') $captures[0].FullName
    if ($LASTEXITCODE -ne 0) { throw 'Capture analysis failed' }
    $result = $json | ConvertFrom-Json
    if ($result.laps.Count -ne $Loops) { throw 'Unexpected lap count' }
    $result.total
}
