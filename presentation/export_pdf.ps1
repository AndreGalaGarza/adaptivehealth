# Render a .pptx with the installed PowerPoint: PDF, per-slide PNGs and a text-overflow report.
param([Parameter(Mandatory)][string]$Deck, [Parameter(Mandatory)][string]$OutDir)
$ErrorActionPreference = 'Stop'
$app = New-Object -ComObject PowerPoint.Application
$p = $null
try {
    $p = $app.Presentations.Open($Deck, -1, 0, 0)   # read-only, no window
    $p.SaveAs((Join-Path $OutDir 'slides.pdf'), 32)
    $issues = @()
    $W = $p.PageSetup.SlideWidth; $H = $p.PageSetup.SlideHeight
    foreach ($s in $p.Slides) {
        $s.Export((Join-Path $OutDir ('slide{0:d2}.png' -f $s.SlideIndex)), 'PNG', 1600, 900)
        foreach ($sh in $s.Shapes) {
            if ($sh.Left -lt -1 -or $sh.Top -lt -1 -or ($sh.Left + $sh.Width) -gt ($W + 1) -or ($sh.Top + $sh.Height) -gt ($H + 1)) {
                $issues += "slide $($s.SlideIndex): $($sh.Name) leaves the slide"
            }
            if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
                $r = $sh.TextFrame.TextRange
                $bottom = $r.BoundTop + $r.BoundHeight
                if ($bottom -gt ($H + 1) -or $bottom -gt ($sh.Top + $sh.Height + 6)) {
                    $issues += "slide $($s.SlideIndex): text overflows $($sh.Name) by $([math]::Round($bottom - $sh.Top - $sh.Height,1)) pt"
                }
            }
            if ($sh.HasTable) {
                if (($sh.Top + $sh.Height) -gt ($H + 1)) { $issues += "slide $($s.SlideIndex): table too tall" }
            }
        }
    }
    "slides=$($p.Slides.Count)"
    "issues=$($issues.Count)"
    $issues
}
finally {
    if ($p) { $p.Close() }
    if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
