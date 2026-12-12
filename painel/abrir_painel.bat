@echo off
rem Abre a pagina da IA (interface da banca). Precisa da API no ar: python -m malha.subir_tudo subir
cd /d "%~dp0"
start "Servidor do painel (feche para parar)" python -m http.server 8090
ping -n 3 127.0.0.1 >nul
start "" http://localhost:8090/ia.html
