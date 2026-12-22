$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    python -m PyInstaller --noconfirm --onefile --windowed --name 'FVMP 1.0' `
        --icon sora.ico --add-data 'sora.ico;.' --version-file fvmp_version.txt `
        --hidden-import _cffi_backend --hidden-import mutagen.mp3 --hidden-import mutagen.flac `
        --hidden-import mutagen.oggvorbis --hidden-import mutagen.wave `
        --exclude-module scipy --exclude-module pandas --exclude-module matplotlib `
        --exclude-module pygame --exclude-module IPython --exclude-module pytest `
        --exclude-module cv2 --exclude-module setuptools music_player.py
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
