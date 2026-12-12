@echo off
rem Abre a página da IA (interface da banca) no navegador. Precisa da API no ar (malha: python -m malha.subir_tudo subir).
cd /d "%~dp0"
start "" http://localhost:8090/ia.html
python -m http.server 8090
