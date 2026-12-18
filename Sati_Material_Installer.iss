#define MyAppName "Sati Material"
#define MyAppVersion "2.1.1"
#define MyAppPublisher "Manit-Ch"
#define MyAppURL "https://github.com/Manit-Ch/Sati_Material"
#define MyAppExeName "Sati_Material_v2.exe"

[Setup]
AppId={{8D6E4B7C-3B4D-4F55-9A1B-1C2D3E4F5A6B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={localappdata}\Sati_Material
DefaultGroupName={#MyAppName}
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=Sati_Material_Setup
SetupIconFile=price.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=force
RestartApplications=no
AppMutex=Global\Sati_Material_Widget_Mutex_v2

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "dist\Sati_Material_v2\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\ถอนการติดตั้ง {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Parameters: "--relaunch"; WorkingDir: "{app}"; Description: "เปิดโปรแกรม {#MyAppName} ทันที"; Flags: nowait

[UninstallDelete]
Type: files; Name: "{userstartup}\Sati_Material.vbs"
