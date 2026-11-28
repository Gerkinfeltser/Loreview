@echo off
rem Double-click: starts Loreview and opens it in the browser (in game: F7, with Magelight UI). Close this window to stop it.
cd /d "%~dp0"
title Loreview
python serve.py %*
pause
