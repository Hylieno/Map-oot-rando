# Runs independently of the portable app after its process releases the files.
$ErrorActionPreference = 'Stop'
$plan = $env:MAP_OOT_UPDATE_PLAN | ConvertFrom-Json
Remove-Item Env:MAP_OOT_UPDATE_PLAN
$installation = Split-Path -Parent $plan.executable
$bundle = Join-Path $plan.stage 'Map-oot-rando'
$backup = Join-Path $plan.stage 'backup'
$installed = [System.Collections.Generic.List[object]]::new()
$saved = [System.Collections.Generic.List[object]]::new()
$keepBackup = $false
$canRestart = $false
$ownsMutex = $false

function Move-BundleEntry($source, $destination) {
    $item = Get-Item -LiteralPath $source -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Le fichier de l'application est un lien : $source"
    }
    if ($item.PSIsContainer) {
        [IO.Directory]::Move($source, $destination)
    } else {
        [IO.File]::Move($source, $destination)
    }
}

function Start-Map {
    $workingDirectory = $plan.cwd
    if (-not [IO.Directory]::Exists($workingDirectory)) {
        $workingDirectory = $installation
    }
    $launch = @{ FilePath = $plan.executable; WorkingDirectory = $workingDirectory }
    if ($plan.arguments) {
        $launch.ArgumentList = $plan.arguments
    }
    Start-Process @launch
}

$sha = [Security.Cryptography.SHA256]::Create()
$lockName = [BitConverter]::ToString($sha.ComputeHash(
    [Text.Encoding]::UTF8.GetBytes($installation.ToUpperInvariant())))
$sha.Dispose()
$mutex = [Threading.Mutex]::new($false, "Local\Map-oot-rando-$lockName")
try {
    $oldProcess = Get-Process -Id $plan.pid -ErrorAction SilentlyContinue
    if ($oldProcess) {
        Wait-Process -InputObject $oldProcess -Timeout 45
    }
    try {
        $ownsMutex = $mutex.WaitOne(0)
    } catch [Threading.AbandonedMutexException] {
        $ownsMutex = $true
    }
    if (-not $ownsMutex) {
        return
    }
    $versionFile = Join-Path $installation '_internal\map_oot_rando\VERSION'
    if ([IO.File]::ReadAllText($versionFile).Trim() -ne $plan.currentTag) {
        return
    }
    $canRestart = $true
    [void][IO.Directory]::CreateDirectory($backup)
    $exeName = Split-Path -Leaf $plan.executable
    $entries = @(
        @{ archive = 'Map-oot-rando.exe'; local = $exeName }
        @{ archive = '_internal'; local = '_internal' }
    )
    foreach ($name in $plan.documents) {
        $entries += @{ archive = $name; local = $name }
    }
    foreach ($entry in $entries) {
        $destination = Join-Path $installation $entry.local
        $previous = Join-Path $backup $entry.local
        if (Test-Path -LiteralPath $destination) {
            Move-BundleEntry $destination $previous
            $saved.Add(@{ source = $previous; destination = $destination })
        }
    }
    # Publish the new executable only once the rest of its bundle is in place.
    foreach ($entry in ($entries | Select-Object -Skip 1) + @($entries[0])) {
        $destination = Join-Path $installation $entry.local
        $source = Join-Path $bundle $entry.archive
        Move-BundleEntry $source $destination
        $installed.Add(@{ source = $destination; destination = $source })
    }
    Start-Map
} catch {
    $failure = $_.Exception.Message
    try {
        for ($index = $installed.Count - 1; $index -ge 0; $index--) {
            $item = $installed[$index]
            Move-BundleEntry $item.source $item.destination
        }
        for ($index = $saved.Count - 1; $index -ge 0; $index--) {
            $item = $saved[$index]
            Move-BundleEntry $item.source $item.destination
        }
    } catch {
        $keepBackup = $true
        $failure += "`nLes fichiers de récupération sont dans $($plan.stage)."
    }
    if ($canRestart -and -not $keepBackup) {
        try {
            $env:MAP_OOT_UPDATE_FAILURE = $failure
            Start-Map
            exit 1
        } catch {
            $failure += "`nOuvrez de nouveau $($plan.executable) pour relancer la carte."
        }
    }
    Add-Type -AssemblyName PresentationFramework
    [void][System.Windows.MessageBox]::Show("La mise à jour a échoué.`n$failure", 'Map-oot-rando',
                                          [System.Windows.MessageBoxButton]::OK,
                                          [System.Windows.MessageBoxImage]::Warning)
    exit 1
} finally {
    if ($ownsMutex) {
        $mutex.ReleaseMutex()
    }
    $mutex.Dispose()
    if (-not $keepBackup) {
        try {
            [IO.Directory]::Delete($plan.stage, $true)
        } catch {
            # The application has already been restored or relaunched.
        }
    }
}
