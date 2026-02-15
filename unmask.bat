@echo off
cd /d %~dp0
if "%1"=="" (
    echo Usage: unmask.bat ^<input_path^> ^<output_path^>
    echo Example: unmask.bat masked.sql restored.sql
    pause
    exit /b
)
python src/cli.py unmask %1 %2 --mapping mapping.json
echo Finished unmasking.
pause
