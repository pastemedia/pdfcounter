@echo off
pip install -r requirements.txt
pyinstaller --noconsole --onefile --name "PDF Page Counter Pro" --add-data "app;app" main.py
pause
