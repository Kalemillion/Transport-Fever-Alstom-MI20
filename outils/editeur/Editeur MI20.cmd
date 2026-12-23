@echo off
chcp 65001 >nul
title Editeur MI20
set PYTHONUTF8=1
python "%~dp0serveur.py"
if errorlevel 1 pause
