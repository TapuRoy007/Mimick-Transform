# mimick-transform Windows Setup Script
# This script downloads (or copies) the standalone .exe and adds it to the user's PATH.

$InstallDir = "$HOME\AppData\Local\mimick"
$ExeName = "mimick-converter.exe"
$SourceExe = "dist\$ExeName"

# 1. Create installation directory
if (!(Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Force -Path $InstallDir
}

# 2. Copy the executable (if running from repo) or download (future)
if (Test-Path $SourceExe) {
    Copy-Item -Path $SourceExe -Destination "$InstallDir\$ExeName" -Force
    Write-Host "✅ Copied $ExeName to $InstallDir" -ForegroundColor Green
} else {
    Write-Host "❌ Could not find $SourceExe. Make sure you've built it first!" -ForegroundColor Red
    exit 1
}

# 3. Add to User PATH if not already there
$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($UserPath -notlike "*$InstallDir*") {
    $NewPath = "$UserPath;$InstallDir"
    [Environment]::SetEnvironmentVariable("Path", $NewPath, "User")
    Write-Host "✅ Added $InstallDir to your User PATH." -ForegroundColor Green
    Write-Host "🚀 Restart your terminal to use the 'mimick-converter' command from anywhere!" -ForegroundColor Cyan
} else {
    Write-Host "ℹ️ $InstallDir is already in your PATH." -ForegroundColor Gray
}

Write-Host "`nInstallation complete! You can now use: mimick-converter --help" -ForegroundColor Yellow
