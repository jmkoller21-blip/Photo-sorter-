; Inno Setup script. Build the PyInstaller output first, then compile this file with ISCC.
; Output: dist/PhotoSorter-Setup.exe
#define AppVersion "0.2.0"

[Setup]
AppName=Photo Sorter
AppVersion={#AppVersion}
DefaultDirName={autopf}\Photo Sorter
DefaultGroupName=Photo Sorter
OutputDir=..\..\dist
OutputBaseFilename=PhotoSorter-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest

[Files]
Source: "..\..\dist\PhotoSorter\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\Photo Sorter"; Filename: "{app}\PhotoSorter.exe"
Name: "{autodesktop}\Photo Sorter"; Filename: "{app}\PhotoSorter.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Run]
Filename: "{app}\PhotoSorter.exe"; Description: "Launch Photo Sorter"; Flags: nowait postinstall skipifsilent
