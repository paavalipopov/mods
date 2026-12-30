@echo off
title Khrusch test - close this window to stop the game
rem Starts Project Zomboid without Steam, for testing ProjectKhrusch. It goes into the game's folder.
rem Zomboid\Lua\khrusch_options.txt: one line of extra options for Java; without that file it is debug mode.
rem Zomboid\Lua\khrusch_args.txt: one line of options for the game, such as -cachedir=C:\Users\me\Zomboid\khrusch_tmp\lab1
rem for a separate folder with its own mods, settings and saves.
rem While Zomboid\Lua\khrusch_again.txt says "yes", the game starts again after it was closed (at most 20 times).
cd /d "%~dp0"
set _JAVA_OPTIONS=
set LUA=%USERPROFILE%\Zomboid\Lua
set /a runs=0
:again
set /a runs+=1
set OPTIONS=-Ddebug
set ARGS=
if exist "%LUA%\khrusch_options.txt" set /p OPTIONS=<"%LUA%\khrusch_options.txt"
if exist "%LUA%\khrusch_args.txt" set /p ARGS=<"%LUA%\khrusch_args.txt"
echo Start %runs%, with %OPTIONS% %ARGS%
".\jre64\bin\java.exe" -Djava.awt.headless=true --enable-native-access=ALL-UNNAMED --add-exports=java.base/jdk.internal.misc=ALL-UNNAMED -Dzomboid.steam=0 -Dzomboid.znetlog=1 %OPTIONS% -XX:-CreateCoredumpOnCrash -XX:-OmitStackTraceInFastThrow -XX:+UseZGC -Xmx3072m "-Djava.library.path=./win64/;./" -cp "./;projectzomboid.jar" zombie.gameStates.MainScreenState %ARGS% >nul 2>"%USERPROFILE%\Zomboid\khrusch_java.txt"
echo The game has closed, code %errorlevel%.
if %runs% geq 20 goto end
findstr /b /c:"yes" "%LUA%\khrusch_again.txt" >nul 2>nul
if errorlevel 1 goto end
ping -n 6 127.0.0.1 >nul
goto again
:end
echo Done. This window closes by itself.
ping -n 6 127.0.0.1 >nul
