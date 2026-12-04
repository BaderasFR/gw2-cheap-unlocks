@echo off
REM Cree LeDenicheur.exe (Windows). Necessite Python installe (python.org, "Add Python to PATH").
python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --name LeDenicheur gw2_cheap_unlocks.py
echo.
echo Fichier genere : dist\LeDenicheur.exe
pause
