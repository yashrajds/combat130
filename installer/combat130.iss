#define AppName "COMBAT130"
#define AppVersion GetEnv("GITHUB_REF_NAME")
#define AppPublisher "COMBAT130 contributors"

[Setup]
AppId={{643BE329-228B-4D05-8D08-13582A3D2B8B}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={localappdata}\Programs\COMBAT130
DefaultGroupName=COMBAT130
OutputDir=..\dist
OutputBaseFilename=COMBAT130-Setup-x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
Uninstallable=yes
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
UninstallDisplayIcon={app}\COMBAT130.exe

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\COMBAT130\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\COMBAT130"; Filename: "{app}\COMBAT130.exe"
Name: "{autodesktop}\COMBAT130"; Filename: "{app}\COMBAT130.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\COMBAT130.exe"; Description: "Launch COMBAT130"; Flags: postinstall nowait skipifsilent
