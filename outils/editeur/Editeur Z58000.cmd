@echo off
chcp 65001 >nul
title Editeur Z58000
set PYTHONUTF8=1
python "%~dp0serveur.py" z58000
if errorlevel 1 pause
