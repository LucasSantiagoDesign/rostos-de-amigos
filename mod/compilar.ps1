# Compila o mod com o compilador que ja vem no Windows. Precisa do jogo com o BepInEx instalado.
#   powershell -ExecutionPolicy Bypass -File mod\compilar.ps1 -Jogo "C:\...\PC Store Simulator Together"
param([Parameter(Mandatory = $true)][string]$Jogo)
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$raiz = Split-Path $PSScriptRoot
$dados = Get-ChildItem -LiteralPath $Jogo -Directory -Filter '*_Data' | Select-Object -First 1
$core = Join-Path $Jogo 'BepInEx\core'
if (-not $dados) { throw "Nao achei a pasta *_Data em $Jogo" }
if (-not (Test-Path -LiteralPath "$core\BepInEx.dll")) { throw "BepInEx nao encontrado em $core. Instale primeiro (docs\1-preparar.md)." }
$nomes = 'mscorlib', 'netstandard', 'System', 'System.Core', 'Assembly-CSharp', 'Fusion.Runtime', 'Fusion.Common', 'Fusion.Log',
    'Unity.InputSystem', 'Unity.TextMeshPro', 'UnityEngine', 'UnityEngine.CoreModule', 'UnityEngine.AnimationModule',
    'UnityEngine.ImageConversionModule', 'UnityEngine.IMGUIModule', 'UnityEngine.TextRenderingModule', 'UnityEngine.UI',
    'UnityEngine.UIModule', 'UnityEngine.SharedInternalsModule', 'UnityEngine.MathematicsModule'
$refs = @($nomes | ForEach-Object { "-r:$($dados.FullName)\Managed\$_.dll" }) + "-r:$core\BepInEx.dll" + "-r:$core\0Harmony.dll"
$saida = "$raiz\RostosAmigos\RostosAmigos.dll"
& $csc -nologo -noconfig -nostdlib -target:library -optimize+ -codepage:65001 "-out:$saida" $refs "$PSScriptRoot\RostosAmigos.cs"
if ($LASTEXITCODE) { throw 'Nao compilou.' }
"Pronto: $saida"
