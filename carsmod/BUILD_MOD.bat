@echo off
setlocal
cd /d "%~dp0"

where java >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Java не найден. Установи Java 17 или 21 и запусти этот файл снова.
  pause
  exit /b 1
)

set "GRADLE_VERSION=8.8"
set "GRADLE_HOME=%LOCALAPPDATA%\carsmod-gradle\gradle-%GRADLE_VERSION%"

if not exist "%GRADLE_HOME%\bin\gradle.bat" (
  echo Скачиваю Gradle %GRADLE_VERSION%...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "& { $ErrorActionPreference = 'Stop'; $root = Join-Path $env:LOCALAPPDATA 'carsmod-gradle'; New-Item -ItemType Directory -Force -Path $root | Out-Null; $zip = Join-Path $env:TEMP 'gradle-8.8-bin.zip'; Invoke-WebRequest -Uri 'https://services.gradle.org/distributions/gradle-8.8-bin.zip' -OutFile $zip; Expand-Archive -Path $zip -DestinationPath $root -Force }"
  if errorlevel 1 (
    echo [ERROR] Не удалось скачать Gradle. Проверь подключение к интернету.
    pause
    exit /b 1
  )
)

echo.
echo Собираю Supercars для Minecraft 1.20.1 Forge...
call "%GRADLE_HOME%\bin\gradle.bat" --no-daemon clean build
if errorlevel 1 (
  echo.
  echo [ERROR] Сборка не удалась. Скопируй текст ошибки и отправь его мне.
  pause
  exit /b 1
)

echo.
echo [ГОТОВО] Файл мода находится здесь:
echo %~dp0build\libs\carsmod-1.0.0.jar
if exist "%~dp0build\libs\carsmod-1.0.0.jar" explorer "%~dp0build\libs"
pause
