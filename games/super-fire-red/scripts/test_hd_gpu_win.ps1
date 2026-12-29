# Compile test_hd_gpu_win.c using the native x86 SDK on a Linux host with MinGW.
# sdk=/path/to/SDL2-2.30.11/i686-w64-mingw32
# i686-w64-mingw32-gcc -O2 -Wall -Wextra -Werror -I$sdk/include/SDL2 scripts/test_hd_gpu_win.c -L$sdk/lib -lSDL2 -ldxguid -o probe.exe
# From Windows, pass -Probe <compiled-exe> -Scene <240x160 or 320x160 PNG>.
param(
    [string]$Probe,
    [string]$Scene,
    [string]$OutputDirectory,
    [switch]$ReuseCapture
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$game = Split-Path $PSScriptRoot
$root = Split-Path (Split-Path $game)
if (!$OutputDirectory) { $OutputDirectory = Join-Path $root 'output/gpu104' }
if (!$Scene) { $Scene = Join-Path $root 'output/compare103/curves/rayquaza/corner-case1-step6.png' }
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$work = (Resolve-Path $OutputDirectory).Path
if (!$ReuseCapture) {
    if (!$Probe) { throw 'Pass -Probe with the path to the compiled test executable.' }
    $binary = (Resolve-Path $Probe).Path
    $inputImage = [Drawing.Image]::FromFile((Resolve-Path $Scene).Path)
    try {
        $inputImage.Save((Join-Path $work 'scene.bmp'), [Drawing.Imaging.ImageFormat]::Bmp)
    } finally { $inputImage.Dispose() }
    $native = Join-Path $game 'output/pc/windows'
    if (Test-Path (Join-Path (Split-Path $binary) 'SDL2.dll')) {
        $local = (Get-FileHash (Join-Path (Split-Path $binary) 'SDL2.dll')).Hash
        if ($local -ne (Get-FileHash (Join-Path $native 'SDL2.dll')).Hash) {
            throw 'The probe must use the same SDL2.dll as the Windows build.'
        }
    }
    $oldPath = $env:Path
    Push-Location $work
    try {
        $env:Path = "$native;$oldPath"
        & $binary scene.bmp | Tee-Object -FilePath report.txt
        if ($LASTEXITCODE) { throw "GPU test failed ($LASTEXITCODE)" }
    } finally {
        $env:Path = $oldPath
        Pop-Location
    }
}

$metrics = ConvertFrom-StringData (Get-Content (Join-Path $work 'report.txt') -Raw)
if ($metrics.size -ne '3840x2160' -or $metrics.backend -ne 'direct3d11') { throw 'Invalid GPU output.' }
$hashes = foreach ($scale in 1,2,4) {
    $bmp = Join-Path $work "frame$scale.bmp"
    $png = Join-Path $work "frame$scale.png"
    $capture = [Drawing.Bitmap]::FromFile($bmp)
    try {
        if ($capture.Width -ne 3840 -or $capture.Height -ne 2160) { throw 'Invalid capture size' }
        $samples = for ($y = 200; $y -lt 1960; $y += 48) {
            for ($x = 600; $x -lt 3240; $x += 48) {
                $capture.GetPixel($x,$y).ToArgb()
            }
        }
        if (($samples | Sort-Object -Unique).Count -lt 16) { throw 'Blank or low-color frame' }
        $capture.Save($png, [Drawing.Imaging.ImageFormat]::Png)
    } finally { $capture.Dispose() }
    (Get-FileHash $png).Hash
}
if (($hashes | Sort-Object -Unique).Count -ne 3) { throw 'Duplicate frames detected.' }

$report = [System.Net.WebUtility]::HtmlEncode($metrics.adapter)
$table = foreach ($scale in 1,2,4) {
    $mode = if ($scale -eq 1) { 'Original' } else { "$scale×" }
    $total = $metrics["scale$($scale)_ms"]
    $drawing = $metrics["scale$($scale)_draw_ms"]
    "<tr><td><a href='frame$scale.png'>$mode ↗</a></td><td>$total</td><td>$drawing</td></tr>"
}
@"
<!doctype html><html lang="pt-BR"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Prova em 4K</title><style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui;background:#09121c;color:#eff6ff;margin:auto;max-width:1340px;padding:3vw}h1{font-size:clamp(26px,4vw,46px);margin:12px 0}a,small{color:#68e7d7}p{color:#bed1e4;max-width:88ch}section,nav{display:flex;flex-wrap:wrap;gap:14px}
nav{align-items:center;margin:22px 0}button,select{background:#16283e;border:1px solid #47738c;color:#f2f8ff;font:inherit;cursor:pointer;padding:8px 14px;border-radius:10px}
figure{margin:0;flex:1;min-width:min(100%,360px)}figcaption{margin-bottom:8px}div{overflow:hidden;background:#000;aspect-ratio:16/9;border-radius:10px;position:relative}
img{width:100%;display:block;position:absolute;image-rendering:pixelated}table{width:100%;text-align:right;border-collapse:collapse}th,td{padding:10px;border-bottom:1px solid #264466}th:first-child,td:first-child{text-align:left}th{font-size:14px}a{text-decoration-thickness:1px}
</style><small>POKÉMON G WORLD / DIRECT3D 11</small><h1>Comparação em 3840 × 2160</h1>
<p>$report · Leituras de uma superfície 4K fora da tela. O mesmo quadro de $($metrics.input) passa pelo filtro C do jogo e pela textura SDL2. Selecione uma área para conferir os detalhes ou abra o PNG completo.</p>
<nav><label>Antes <select id="selectLeft"><option value="1">Original</option><option value="2" selected>Filtro 2×</option></select></label>
<label>Recorte <select id="crop"><option value="0">Tela inteira</option><option value="1" selected>Treinador e acompanhante</option><option value="2">Telhado</option><option value="3">Água</option></select></label></nav>
<section><figure><figcaption><a id="a" href="frame2.png">Antes · 2× ↗</a></figcaption><div><img src="frame2.png" alt="Antes"></div></figure>
<figure><figcaption><a href="frame4.png">Depois · 4× ↗</a></figcaption><div><img src="frame4.png" alt="Depois"></div></figure></section>
<h2>Tempo médio em milissegundos por quadro</h2><table><tr><th>Modo</th><th>Filtro, envio e desenho</th><th>Desenho via D3D11</th></tr>
$($table -join '')
</table><p>Primeiro teste com dez quadros de aquecimento e $($metrics.frames) repetições, incluindo uma leitura final amortizada. Segundo teste com marcas de tempo da GPU em $($metrics.frames) limpezas e desenhos da textura já carregada. A medição exclui a lógica do jogo, o áudio e a apresentação ao monitor.</p>
<script>
const left=document.querySelector('#selectLeft'), crop=document.querySelector('#crop'), imgs=document.querySelectorAll('img'), link=document.querySelector('#a');
function render(){
 const [x,y,w]=[[0,0,3840],[1240,830,1344],[960,1230,960],[2880,540,960]][+crop.value];
 for(const i of imgs){i.style.width=3840/w*100+'%';i.style.left=-x/w*100+'%';i.style.top=-y/(w*9/16)*100+'%'}
 link.href=imgs[0].src='frame'+left.value+'.png';link.textContent='Antes · '+(left.value==='1'?'original':'2×')+' ↗';
}
left.onchange=crop.onchange=render;render();
</script></html>
"@ | Set-Content (Join-Path $work 'index.html') -Encoding utf8
Write-Output "PASS $work/index.html"
