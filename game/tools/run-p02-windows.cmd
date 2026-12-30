@echo off
setlocal
cd /d "%~dp0.."
set "GODOT="
where godot.exe >nul 2>&1 && set "GODOT=godot.exe"
if not defined GODOT where godot4.exe >nul 2>&1 && set "GODOT=godot4.exe"
if not defined GODOT for %%G in ("%USERPROFILE%\Downloads\Godot_v4.8-stable_win64_console.exe" "%USERPROFILE%\Downloads\Godot_v4.8-stable_win64.exe" "%USERPROFILE%\Downloads\Godot_v4.8-stable_win64\Godot_v4.8-stable_win64_console.exe" "%USERPROFILE%\Downloads\Godot_v4.8-stable_win64\Godot_v4.8-stable_win64.exe") do if not defined GODOT if exist "%%~G" set "GODOT=%%~G"
if not defined GODOT (
  echo Godot 4.8 exe topilmadi. To'liq exe yo'lini kiriting:
  set /p "GODOT="
)
set "GODOT=%GODOT:"=%"
"%GODOT%" --version > "%TEMP%\last-orbit-godot-version.txt"
if errorlevel 1 goto fail
findstr /L /C:"4.8.stable.official.6b1d9928d" "%TEMP%\last-orbit-godot-version.txt" >nul
if errorlevel 1 (
  echo Godot 4.8 stable official talab qilinadi.
  goto fail
)
type "%TEMP%\last-orbit-godot-version.txt"
echo Importing project...
"%GODOT%" --headless --path "%CD%" --editor --import --quit
if errorlevel 1 goto fail
echo 1/3: Foundation startup.
"%GODOT%" --path "%CD%" --quit-after 180
if errorlevel 1 goto fail
echo 2/3: 35-second graphics benchmark.
"%GODOT%" --path "%CD%" res://scenes/benchmark.tscn --resolution 1280x720
if errorlevel 1 goto fail
echo 3/3: Physical keyboard/controller test.
"%GODOT%" --path "%CD%" res://scenes/input_probe.tscn
if errorlevel 1 goto fail
set "OUT=%CD%\P02-RESULTS"
mkdir "%OUT%" 2>nul
copy /y "%APPDATA%\Godot\app_userdata\LAST ORBIT\benchmark-p02.json" "%OUT%\benchmark-p02.json"
if errorlevel 1 goto fail
copy /y "%APPDATA%\Godot\app_userdata\LAST ORBIT\input-p02.json" "%OUT%\input-p02.json"
if errorlevel 1 goto fail
echo Natijalarni P02-RESULTS papkasidan yuboring:
explorer "%OUT%"
pause
exit /b 0
:fail
echo Sinov yakunlanmadi. Terminaldagi xatoni yuboring.
pause
exit /b 1
