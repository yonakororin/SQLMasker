@echo off
cd /d %~dp0
if "%1"=="" (
    echo Usage: mask.bat ^<input_path^> ^<output_path^>
    echo Example: mask.bat sample.sql masked.sql
    pause
    exit /b
)
python src/cli.py mask %1 %2 --mapping mapping.json
echo Finished masking.
pause
