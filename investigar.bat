@echo off
cd /d "%~dp0"
set /p TOPIC=Tema a investigar: 
python -m app.cli "%TOPIC%"
echo.
echo Investigacion finalizada. Presiona una tecla para cerrar esta ventana.
pause > nul
