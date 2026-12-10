; Inno Setup 6 安装包构建脚本 — AhkKeyMapper | 快捷键映射中心
#define MyAppName "快捷键映射中心"
#define MyAppEngName "AhkKeyMapper"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Kerwin"
#define MyAppURL "https://github.com/Kerwin0126/AhkKeyMapper"
#define MyAppExeName "快捷键映射中心.exe"

[Setup]
AppId={{8E54D32A-7B19-4C8F-9A41-2D6E9C04F126}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyAppEngName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=LICENSE
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=dist\installer
OutputBaseFilename=AhkKeyMapper-Setup-{#MyAppVersion}-x64
SetupIconFile=app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "chinesesimplified"; MessagesFile: "packaging\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式(&D)"; GroupDescription: "附加图标:"

[Files]
Source: "dist\快捷键映射中心\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\快捷键映射中心\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "立即运行 {#MyAppName}"; Flags: nowait postinstall skipifsilent
