@echo off
title Server WebGIS SIG Mangrove Pasir Sakti (SI-PPEM)
echo ============================================================
echo   MENJALANKAN WEBGIS SIG MANGROVE PASIR SAKTI (SI-PPEM)
echo   Alamat WebGIS : http://localhost:8080
echo   Biarkan jendela ini tetap terbuka selama memakai WebGIS.
echo   Tekan Ctrl+C untuk menghentikan server.
echo ============================================================
cd /d "%~dp0"
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:8080"
python -m http.server 8080 --directory webgis
pause
