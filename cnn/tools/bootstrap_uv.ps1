# AI Circuit Assistant installer v1.4 -- Windows PowerShell 5.1 compatible.
# Use a separate .py script rather than passing strings with embedded double quotes to python -c.
param(
    [Parameter(Mandatory=$true)][string]$EnvDir,
    [Parameter(Mandatory=$true)][string]$ProjectDir
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$uvVersion = '0.13.10'
$uvHash = '297b3881fe1adfb922becc2c1613202abb41dc83ea5ff43d472aa087ca1f8683'
$uvUrl = 'https://releases.astral.sh/github/uv/releases/download/0.13.10/uv-x86_64-pc-windows-msvc.zip'
$base = Join-Path $env:LOCALAPPDATA 'ACAI_Runtime'
$toolDir = Join-Path $base 'uv_0.13.10'
$uvExe = Join-Path $toolDir 'uv.exe'
$zip = Join-Path $base 'uv_0.13.10.zip'
$logDir = Join-Path $base 'logs'
$log = Join-Path $logDir 'vision_v14_install.log'
$venvPython = Join-Path $EnvDir 'Scripts\python.exe'
$probeScript = Join-Path $ProjectDir 'tools\env_probe.py'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $base 'managed_python'
$env:UV_CACHE_DIR = Join-Path $base 'uv_cache'
$startedTranscript = $false

function Fail([string]$message) { throw $message }
function RunChecked([string]$filename, [string[]]$arguments, [string]$description) {
    Write-Host "[RUN] $description"
    & $filename @arguments
    $status = $LASTEXITCODE
    if ($status -ne 0) { Fail "$description failed (exit code $status)." }
}
function IsReady([string]$python) {
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        Write-Host "[INFO] Python path not found: $python"
        return $false
    }
    Write-Host "[CHECK] Checking actual Python executable: $python"
    try {
        & $python --version | Out-Host
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[WARN] python.exe --version returned exit code $LASTEXITCODE"
            return $false
        }
        # Separate script avoids Windows PowerShell 5.1 passing nested quotes incorrectly.
        & $python $probeScript --minimal | Out-Host
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[WARN] Version/architecture probe returned exit code $LASTEXITCODE"
            return $false
        }
        return $true
    } catch {
        Write-Host "[WARN] Python executable probe failed: $($_.Exception.Message)"
        return $false
    }
}

try {
    if (-not [Environment]::Is64BitOperatingSystem) {
        Fail 'This starter currently requires 64-bit Windows (x64).'
    }
    if (-not (Test-Path -LiteralPath $probeScript -PathType Leaf)) {
        Fail "Missing environment probe script: $probeScript"
    }
    New-Item -ItemType Directory -Path $toolDir,$logDir -Force | Out-Null
    try {
        Start-Transcript -Path $log -Append -ErrorAction Stop | Out-Null
        $startedTranscript = $true
    } catch { Write-Host '[WARN] Could not start installer transcript. Continuing.' }

    Write-Host '[1/4] Checking existing Python 3.12 virtual environment...'
    $ready = IsReady $venvPython
    if ($ready) {
        Write-Host '[OK] Existing environment works. No Python reinstall or venv recreation needed.'
    }

    Write-Host '[2/4] Finding uv launcher (reusing previous v1.3 download)...'
    $uvReady = $false
    if (Test-Path -LiteralPath $uvExe -PathType Leaf) {
        try {
            $versionText = (& $uvExe --version)
            if (($LASTEXITCODE -eq 0) -and ($versionText -match '0\.13\.10')) { $uvReady = $true }
        } catch { Write-Host "[WARN] Existing uv failed: $($_.Exception.Message)" }
    }
    if (-not $uvReady) {
        Write-Host '[INFO] Downloading pinned uv v0.13.10 (internet required).'
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -UseBasicParsing -Uri $uvUrl -OutFile $zip -ErrorAction Stop
        $computed = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($computed -ne $uvHash) { Fail "uv archive hash mismatch; refusing to run it. Hash: $computed" }
        Expand-Archive -LiteralPath $zip -DestinationPath $toolDir -Force
        if (-not (Test-Path -LiteralPath $uvExe -PathType Leaf)) { Fail "uv.exe not found: $uvExe" }
        RunChecked $uvExe @('--version') 'Checking downloaded uv'
    } else {
        Write-Host "[OK] Reusing uv: $uvExe"
    }

    if (-not $ready) {
        Write-Host '[3/4] Repairing or creating Python 3.12 virtual environment...'
        # Avoid installing system-wide Python; uv handles a private managed runtime.
        RunChecked $uvExe @('python','install','3.12') 'Ensuring managed Python 3.12'
        if (Test-Path -LiteralPath $EnvDir) {
            $suffix = Get-Date -Format 'yyyyMMdd_HHmmss'
            $backup = "$EnvDir.old_$suffix"
            Move-Item -LiteralPath $EnvDir -Destination $backup -ErrorAction Stop
            Write-Host "[INFO] Previous virtual environment preserved at: $backup"
        }
        RunChecked $uvExe @('venv','--python','3.12','--python-preference','only-managed',$EnvDir) 'Creating Python virtual environment'
        if (-not (IsReady $venvPython)) {
            Fail 'Virtual environment was created but Python cannot run. See [WARN] lines above. Check Windows antivirus/quarantine and captured output; do not disable security protections.'
        }
    } else {
        Write-Host '[3/4] Using existing working Python environment.'
    }

    Write-Host '[4/4] Installing and verifying AI dependencies...'
    RunChecked $uvExe @('pip','install','--python',$venvPython,'-r',(Join-Path $ProjectDir 'requirements.txt')) 'Installing CNN dependencies with uv'
    RunChecked $venvPython @($probeScript,'--packages') 'Checking Python and ML packages'
    RunChecked $venvPython @((Join-Path $ProjectDir 'tools\verify_package.py')) 'Checking dataset and model files'

    Write-Host ''
    Write-Host '[SUCCESS] Environment and model package are ready.' -ForegroundColor Green
    Write-Host "[INFO] Detailed log: $log"
    exit 0
} catch {
    Write-Host ''
    Write-Host "[ERROR] $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ScriptStackTrace) {
        Write-Host "[DETAIL] $($_.ScriptStackTrace)" -ForegroundColor Yellow
    }
    Write-Host "[INFO] Detailed log: $log"
    Write-Host '[NOTE] This installer does not disable Windows security, change the PATH, or request administrator rights.'
    exit 1
} finally {
    if ($startedTranscript) { try { Stop-Transcript | Out-Null } catch { } }
}
