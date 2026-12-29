Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile('C:\Users\kenic\Documents\realestate\web_viewer\docs_screenshots\06_costs_drawer.png')

function Crop3($x, $y, $w, $h, $s, $name) {
  $rect = New-Object System.Drawing.Rectangle $x, $y, $w, $h
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.DrawImage($script:src, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), $rect, [System.Drawing.GraphicsUnit]::Pixel)
  $g.Dispose()
  $bw = $w * $s; $bh = $h * $s
  $big = New-Object System.Drawing.Bitmap $bw, $bh
  $g2 = [System.Drawing.Graphics]::FromImage($big)
  $g2.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
  $g2.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
  $g2.DrawImage($bmp, 0, 0, $bw, $bh)
  $g2.Dispose()
  $bmp.Dispose()
  $big.Save("C:\Users\kenic\Documents\realestate\qa\crops\$name")
  $big.Dispose()
  Write-Output "wrote $name ($bw x $bh)"
}

$script:src = $src
# Totals rows (Low/Base/High) — do clean rows show the same line as the High-case row?
Crop3 1190 300 410 120 3 '06_totals_rows.png'
# Single High-case value, ultra zoom — isolate the glyph carrying the horizontal stroke
Crop3 1310 438 110 26 6 '06_highcase_valueA_6x.png'
# Single clean-row value (Total — High, col A) at same ultra zoom for comparison
Crop3 1310 392 110 26 6 '06_totalhigh_valueA_6x.png'

$src.Dispose()
Write-Output 'crops b done'
