param(
    [switch]$InstalarApk,
    [string]$Sdk = "$env:LOCALAPPDATA\Android\Sdk",
    [string]$Dispositivo = $env:ANDROID_SERIAL
)

$ErrorActionPreference = 'Stop'
$raiz = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$adb = Join-Path $Sdk 'platform-tools/adb.exe'
$pacote = 'br.com.unisync.mobile'

function Executar($programa, [string[]]$argumentos) {
    & $programa @argumentos
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao executar $programa (código $LASTEXITCODE). Confira a mensagem acima."
    }
}

if (-not (Test-Path -LiteralPath $adb -PathType Leaf)) {
    throw 'ADB não encontrado. Informe o caminho do Android SDK com -Sdk.'
}

$alvo = @()
if ($Dispositivo) { $alvo = @('-s', $Dispositivo) }
$estado = & $adb @alvo get-state
if ($LASTEXITCODE -ne 0 -or $estado -ne 'device') {
    throw 'Conecte e desbloqueie o celular, aceite a depuração USB e confira a lista com adb devices. Use -Dispositivo se houver mais de um.'
}

Push-Location $raiz
try {
    Executar docker @('compose', 'up', '-d', '--wait')
    Executar $adb ($alvo + @('reverse', 'tcp:5041', 'tcp:5041'))
    Executar $adb ($alvo + @('reverse', 'tcp:8000', 'tcp:8000'))

    if ($InstalarApk) {
        $apk = Join-Path $raiz 'mobile-kotlin/build/docker-apk/app-debug.apk'
        if (-not (Test-Path -LiteralPath $apk -PathType Leaf)) {
            throw 'Gere o APK com docker compose -f docker-compose.yml -f compose.mobile.yml run --build --rm mobile-build.'
        }
        Executar $adb ($alvo + @('install', '-r', $apk))
    }

    $instalado = & $adb @alvo shell pm path $pacote
    if ($LASTEXITCODE -ne 0 -or -not ($instalado -match '^package:')) {
        throw 'UniSync ainda não está instalado. Gere o APK e execute novamente com -InstalarApk.'
    }
    Executar $adb ($alvo + @('shell', 'am', 'start', '-n', "$pacote/.MainActivity"))
    Write-Host 'Web: http://localhost:8081/login/'
    Write-Host 'Celular: abra Running Devices no Android Studio para espelhar.'
} finally {
    Pop-Location
}
