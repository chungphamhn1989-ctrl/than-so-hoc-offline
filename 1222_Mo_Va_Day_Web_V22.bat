@echo off
chcp 65001 >nul
setlocal EnableExtensions
title Ban Do Than So Hoc Pythagoras V2.2 - Menu 1 Cham

:MENU
cls
echo ================================================================
echo    BAN DO THAN SO HOC PYTHAGORAS V2.2 (ZERO-CDN / OFFLINE)
echo    Tu Van Vien: HOANG THI HONG - 0375150507
echo ================================================================
echo.
echo   [1] Mo ngay web Than So Hoc V2.2 tren trinh duyet de xem thu
echo   [2] Day ban cap nhat V2.2 len GitHub Pages
echo   [0] Thoat
echo.
set /p "CHOICE=Nhap lua chon cua ban (1, 2 hoac 0): "

if "%CHOICE%"=="1" goto OPEN_WEB
if "%CHOICE%"=="2" goto PUSH_GH
if "%CHOICE%"=="0" exit /b 0
echo.
echo Lua chon khong hop le. Vui long nhap 1, 2 hoac 0.
timeout /t 2 >nul
goto MENU

:OPEN_WEB
echo.
if exist "%~dp01222_TSH_Pythagoras_V22.html" (
    echo Dang mo 1222_TSH_Pythagoras_V22.html ...
    start "" "%~dp01222_TSH_Pythagoras_V22.html"
) else if exist "%~dp0index.html" (
    echo Khong thay 1222_TSH_Pythagoras_V22.html, dang mo index.html ...
    start "" "%~dp0index.html"
) else (
    echo [LOI] Khong tim thay tep web trong thu muc "%~dp0".
)
echo.
pause
goto MENU

:PUSH_GH
echo.
pushd "%~dp0" >nul
where git >nul 2>&1
if errorlevel 1 (
    echo [LOI] May chua cai dat Git hoac chua them Git vao PATH.
    echo Vui long cai Git for Windows roi thu lai.
    popd >nul
    pause
    goto MENU
)

if not exist ".git" (
    echo [LOI] Thu muc nay chua khoi tao Git repository (.git).
    echo Hay clone tu GitHub hoac chay git init truoc.
    popd >nul
    pause
    goto MENU
)

echo Danh sach tep thay doi hien tai:
echo ----------------------------------------------------------------
git status --short
echo ----------------------------------------------------------------
echo.
set /p "CONFIRM=Ban co chac muon add, commit va push len GitHub Pages? (Y/N): "
if /I not "%CONFIRM%"=="Y" (
    echo Da huy thao tac day len GitHub.
    popd >nul
    pause
    goto MENU
)

set "MSG=feat: Nang cap Than So Hoc Pythagoras V2.2 (9 Tinh nang Vang)"
set /p "CUSTOM_MSG=Nhap ghi chu commit (Enter de dung mac dinh): "
if not "%CUSTOM_MSG%"=="" set "MSG=%CUSTOM_MSG%"

echo.
echo [1/3] Dang git add ...
git add -A
if errorlevel 1 goto GH_ERR

echo [2/3] Dang git commit ...
git commit -m "%MSG%"
if errorlevel 1 (
    echo [THONG BAO] Khong co thay doi moi de commit hoac commit bi dung.
    echo Thu kiem tra trang thai va push neu co commit san...
)

echo [3/3] Dang git push origin main ...
echo (Neu GitHub yeu cau dang nhap/xac thuc, hay thao tac tay trong cua so mo ra.)
git push origin main
if errorlevel 1 goto GH_ERR

echo.
echo [THANH CONG] Da day ban cap nhat V2.2 len GitHub Pages!
echo Trang web se cap nhat sau khoang 30-60 giay.
popd >nul
pause
goto MENU

:GH_ERR
echo.
echo [DUNG AN TOAN] Khong the hoan tat thao tac Git/GitHub.
echo Vui long kiem tra ket noi mang hoac dang nhap GitHub thu cong roi thu lai.
popd >nul
pause
goto MENU
