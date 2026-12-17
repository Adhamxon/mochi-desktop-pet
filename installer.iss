[Setup]
AppName=Mochi Desktop Pet
AppVersion=7.0.0
AppPublisher=Adhamxon Abbasov
DefaultDirName={autopf}\MochiDesktopPet
DefaultGroupName=Mochi Desktop Pet
OutputDir=installer_out
OutputBaseFilename=MochiDesktopPet_Setup_v7
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes

[Files]
Source: "dist\MochiDesktopPet.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "sounds\*"; DestDir: "{app}\sounds"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Mochi Desktop Pet"; Filename: "{app}\MochiDesktopPet.exe"
Name: "{autodesktop}\Mochi Desktop Pet"; Filename: "{app}\MochiDesktopPet.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Run]
Filename: "{app}\MochiDesktopPet.exe"; Description: "Launch Mochi Desktop Pet"; Flags: nowait postinstall skipifsilent
