@echo off
rem Double-click: starts Loreview and opens it in the browser (in game: F7, with Magelight UI). A key in its window stops it.
rem In the mod it sits at the top, beside SKSE\Plugins\Loreview where serve.py is; in the repository, beside serve.py.
cd /d "%~dp0"
if exist "SKSE\Plugins\Loreview\serve.py" cd "SKSE\Plugins\Loreview"
title Loreview
rem the window stays open only if Python is missing or serve.py stops with an error, to read why
python serve.py %* || pause
