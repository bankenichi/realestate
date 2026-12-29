Add-Type -AssemblyName System.Drawing
$src = [System.Drawing.Image]::FromFile('C:\Users\kenic\Documents\realestate\web_viewer\docs_screenshots\06_costs_drawer.png')
New-Item -ItemType Directory -Force -Path 'C:\Users\kenic\Documents\realestate\qa\crops' | Out-Null

$jobs = @(
  @(1190, 430, 410, 44, 3, '06_highcase_row.png'),
  @(1200, 630, 400, 160, 2, '06_crc_note.png')
)
foreach ($j in $jobs) {
  $x = [int]$j[0]; $y = [int]$j[1]; $w = [int]$j[2]; $h = [int]$j[3]; $s = [int]$j[4]; $name = $j[5]
  $bw = [int]($w * $s); $bh = [int]($h * $s)
  $rect = New-Object System.Drawing.Rectangle $x, $y, $w, $h
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, $w, $h), $rect, [System.Drawing.GraphicsUnit]::Pixel)
  $g.Dispose()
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
$src.Dispose()
Write-Output 'crops done'
