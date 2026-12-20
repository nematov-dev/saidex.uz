@echo off
REM Saidex saytini kompyuterda ishga tushirish (Windows)
cd /d "%~dp0"
if not exist .venv (
  echo Virtual muhit yaratilmoqda...
  python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
if not exist .env copy .env.example .env >nul
python manage.py ensure_db || goto :err
python manage.py migrate || goto :err
python manage.py createcachetable || goto :err
python manage.py ensure_admin || goto :err
echo.
echo Sayt:  http://127.0.0.1:8000/
echo Admin: http://127.0.0.1:8000/panel/
echo.
python manage.py runserver
goto :eof
:err
echo.
echo Xatolik yuz berdi. Yuqoridagi xabarni o'qing.
pause
