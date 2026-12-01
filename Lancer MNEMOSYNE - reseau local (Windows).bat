@echo off
chcp 65001 >nul
title MNEMOSYNE - terminal d'archives (reseau local)
cd /d "%~dp0"
where py >nul 2>nul && (py -3 mnemosyne.py --reseau & goto fin)
where python >nul 2>nul && (python mnemosyne.py --reseau & goto fin)
echo  Python est introuvable. Installez-le depuis https://www.python.org/downloads/
:fin
pause
