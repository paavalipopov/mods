@echo off
rem Mirror the game's vanilla media folder into pz_media_src for grepping.
rem Rerun after every game update.

set "GAME_MEDIA=C:\Program Files (x86)\Steam\steamapps\common\ProjectZomboid\media"
set "DEST=%~dp0pz_media_src"

if not exist "%GAME_MEDIA%" (
    echo Game media folder not found: "%GAME_MEDIA%"
    echo Edit GAME_MEDIA at the top of this script.
    goto end
)

rem Copy new and changed files, and remove files the game dropped.
robocopy "%GAME_MEDIA%" "%DEST%" /MIR /R:1 /W:1 /NFL /NDL /NP
if %ERRORLEVEL% GEQ 8 (
    echo Copy failed, robocopy code %ERRORLEVEL%.
    goto end
)

rem Record which game build the copy matches.
copy /Y "%USERPROFILE%\Zomboid\version.txt" "%DEST%\VERSION.txt" >nul
echo Done. pz_media_src now matches build:
type "%DEST%\VERSION.txt"

:end
pause
