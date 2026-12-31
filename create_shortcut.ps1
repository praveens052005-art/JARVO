$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$shell = New-Object -ComObject WScript.Shell
foreach ($folder in "Desktop", "Programs") {
    $link = $shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath($folder)) "JARVO.lnk"))
    $link.TargetPath = Join-Path $root ".venv\Scripts\pythonw.exe"
    $link.Arguments = '"' + (Join-Path $root "main.py") + '"'
    $link.WorkingDirectory = $root
    $link.IconLocation = Join-Path $root "assets\jarvo.ico"
    $link.Save()
}
