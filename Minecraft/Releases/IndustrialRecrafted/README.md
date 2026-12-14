# Industrial Recrafted fork: published build

The jar here is the current release of the fork in `Minecraft/IndustrialRecrafted`. `latest.json` names it, with its version and SHA-256. It needs Minecraft 1.21.1, NeoForge 21.1.262 or newer, Porting Dead Libs 1.1.8 or a later 1.1.x, and Transport-Lib 1.1.0.

## Keeping a game or server up to date

`update-fork.ps1` reads `latest.json` from
`https://raw.githubusercontent.com/paavalipopov/mods/main/Minecraft/Releases/IndustrialRecrafted/latest.json`
and, when the mods folder next to it lacks that jar, downloads it, checks its SHA-256 and moves the older fork jars to `mods-replaced`. It never stops a launch, and keeps a jar with a higher `-fork.N` than the published one. It runs in Windows PowerShell 5.1.

- Prism: put it in the instance's `minecraft` folder. In Edit Instance, Settings, Custom commands, tick Custom commands and set the pre-launch command to `powershell.exe -NoProfile -ExecutionPolicy Bypass -File update-fork.ps1`. Prism runs it from that folder before every launch and shows its output in the log.
- Server: put it next to `mods`, and add `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0update-fork.ps1"` to the start script before the `java` line.

Anyone who can push to this repository can change what these launchers run, so keep the account secure.

## Releasing a version

1. Raise `-fork.N` in `Minecraft/IndustrialRecrafted/gradle.properties`, run `runData` and `build`, and test.
2. Put the new jar here and `git rm` the old one.
3. Write its file name, version and SHA-256 into `latest.json`.
4. Commit and push when the server is about to restart: launchers take the new version on their next start, and a version that adds blocks or items can't join a server that runs the old one. GitHub may serve the old `latest.json` for up to five minutes.
