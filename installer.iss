; Glassify installer (Inno Setup 6)
#define AppVer "1.3.10"

[Setup]
AppId={{6B7F2C1E-4A57-4C1B-9D57-2F1E0C9A7B31}
AppName=Glassy
AppVersion={#AppVer}
AppPublisher=Naviru
AppPublisherURL=https://github.com/mrcaeed/glassify
DefaultDirName={autopf}\Glassify
DefaultGroupName=Glassy
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=Glassify-Setup-{#AppVer}
SetupIconFile=build\glassify.ico
UninstallDisplayIcon={app}\Glassify.exe
Compression=lzma2/ultra
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.22000

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\Glassify\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[InstallDelete]
; shortcuts from before the new name
Type: files; Name: "{autoprograms}\Glassify.lnk"
Type: files; Name: "{autodesktop}\Glassify.lnk"
Type: files; Name: "{autoprograms}\Glassy Naviru.lnk"
Type: files; Name: "{autodesktop}\Glassy Naviru.lnk"

[Icons]
Name: "{autoprograms}\Glassy"; Filename: "{app}\Glassify.exe"
Name: "{autodesktop}\Glassy"; Filename: "{app}\Glassify.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Glassify.exe"; Description: "{cm:LaunchProgram,Glassy}"; Flags: nowait postinstall runasoriginaluser

[Registry]
; the app's own 'Start with Windows' entry is removed on uninstall
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "Glassify"; Flags: uninsdeletevalue

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/IM Glassify.exe /F"; Flags: runhidden; RunOnceId: "GlassifyStop"
; put Windows back exactly as it was before Glassify
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\scripts\restore.ps1"""; Flags: runhidden waituntilterminated; RunOnceId: "GlassifyRestore"

[Code]
// an update must not be blocked by the running app (it lives next to the clock): close it first
function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/IM Glassify.exe /F', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Sleep(2500);   { the app and its taskbar need a moment to let go of their files }
  Result := '';
end;
