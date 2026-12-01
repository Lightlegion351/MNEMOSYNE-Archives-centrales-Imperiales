@echo off
chcp 65001 >nul
title MNEMOSYNE - terminal d'archives
cd /d "%~dp0"
where py >nul 2>nul && (py -3 mnemosyne.py %* & goto fin)
where python >nul 2>nul && (python mnemosyne.py %* & goto fin)
echo.
echo  Python est introuvable sur cet ordinateur.
echo  Installez-le depuis https://www.python.org/downloads/
echo  (cochez "Add python.exe to PATH" pendant l'installation),
echo  puis relancez ce fichier.
echo.
:fin
pause
