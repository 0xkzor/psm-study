# Second reader: Windows' own OCR, with a box for every word. Resumable, one page at a time.
# powershell -NoProfile -ExecutionPolicy Bypass -File tools\win_ocr.ps1 -In <folder with NNN.jpg|png> -Out <folder>
# Writes <Out>\NNN.json : {"w":..,"h":..,"lines":[[["word",x,y,w,h],...],...]}  (pixels of the input picture)
param([string]$In,[string]$Out)
$ErrorActionPreference='Stop'
(Get-Process -Id $PID).PriorityClass='BelowNormal'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Storage.StorageFile,Windows.Foundation,ContentType=WindowsRuntime]
$m=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Wait-Op($o,$t){$k=$m.MakeGenericMethod($t).Invoke($null,@($o));$k.Wait()|Out-Null;$k.Result}
$In=(Resolve-Path $In).Path;New-Item -ItemType Directory -Force $Out|Out-Null;$Out=(Resolve-Path $Out).Path
$e=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]::new('en-US'))
$utf=New-Object System.Text.UTF8Encoding($false)
foreach($p in Get-ChildItem $In -File|?{$_.Extension -in '.jpg','.png'}|Sort-Object Name){
  $o=Join-Path $Out ($p.BaseName+'.json'); if(Test-Path $o){continue}
  $f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p.FullName)) ([Windows.Storage.StorageFile])
  $s=Wait-Op ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $d=Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $b=Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $r=Wait-Op ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
  $L=foreach($l in $r.Lines){'['+((@($l.Words)|%{$q=$_.BoundingRect;'['+(ConvertTo-Json $_.Text -Compress)+','+[int]$q.X+','+[int]$q.Y+','+[int]$q.Width+','+[int]$q.Height+']'}) -join ',')+']'}
  [IO.File]::WriteAllText($o,'{"w":'+$b.PixelWidth+',"h":'+$b.PixelHeight+',"lines":['+(@($L) -join ',')+']}',$utf)
  $b.Dispose();$s.Dispose();"$($p.BaseName) done"
}
