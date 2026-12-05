; Inno Setup: установочный пакет калькулятора для Windows
; Сначала соберите exe:  pyinstaller --onefile --windowed --name Calculator gui.py
; Затем откройте этот файл в Inno Setup и нажмите Compile (или: iscc calculator.iss)

[Setup]
AppName=Калькулятор
AppVersion=1.0
AppPublisher=КБ-3, практическая работа 4
DefaultDirName={autopf}\Calculator
DefaultGroupName=Калькулятор
OutputDir=installer
OutputBaseFilename=CalculatorSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Files]
Source: "dist\Calculator.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Калькулятор"; Filename: "{app}\Calculator.exe"
Name: "{autodesktop}\Калькулятор"; Filename: "{app}\Calculator.exe"

[Run]
Filename: "{app}\Calculator.exe"; Description: "Запустить калькулятор"; Flags: nowait postinstall skipifsilent
