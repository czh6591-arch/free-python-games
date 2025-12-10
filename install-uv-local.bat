@echo off
setlocal
echo Installing uv locally...
powershell -c "irm https://astral.sh/uv/install.ps1 | iex -- InstallDir .\.uv"
echo Adding uv to PATH...
set PATH=%CD%\.uv;%PATH%
echo Installation complete! Run 'uv run cannon' to start the game.