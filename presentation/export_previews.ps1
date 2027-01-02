<#
.SYNOPSIS
    Export all slides of KKMM4833_Group1_Presentation.pptx to 1920x1080 PNG previews
    using native Microsoft PowerPoint COM automation.
#>
param(
    [string]$PptxPath = (Join-Path $PSScriptRoot "KKMM4833_Group1_Presentation.pptx"),
    [string]$OutDir   = (Join-Path $PSScriptRoot "preview_pngs"),
    [int]$Width       = 1920,
    [int]$Height      = 1080
)

$ErrorActionPreference = "Stop"

$resolvedPptx = (Resolve-Path $PptxPath).Path
if (-not (Test-Path $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
} else {
    Get-ChildItem -Path $OutDir -Filter "*.png" | Remove-Item -Force
}
$resolvedOut = (Resolve-Path $OutDir).Path

$pp = $null
$pres = $null
try {
    $pp = New-Object -ComObject PowerPoint.Application
    # Open read-only, untitled=false, withWindow=false (msoFalse=0, msoTrue=-1)
    $pres = $pp.Presentations.Open($resolvedPptx, -1, 0, 0)
    $count = $pres.Slides.Count
    for ($i = 1; $i -le $count; $i++) {
        $slideFile = Join-Path $resolvedOut ("slide_{0:D2}.png" -f $i)
        $pres.Slides.Item($i).Export($slideFile, "PNG", $Width, $Height)
    }
    Write-Output "Exported $count slides to $resolvedOut (${Width}x${Height})"
}
finally {
    if ($pres -ne $null) {
        try { $pres.Close() } catch {}
        [void][System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres)
    }
    if ($pp -ne $null) {
        try { $pp.Quit() } catch {}
        [void][System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp)
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
