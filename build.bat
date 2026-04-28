@echo off
chcp 65001 >nul
echo ========================================
echo   倒计时工具 EXE 打包脚本
echo ========================================
echo.
echo [1/3] 安装依赖...
pip install PyQt5 pyinstaller
echo.
echo [2/3] 打包为 EXE...
pyinstaller --onefile --noconsole --name "CountdownTimer" countdown.py
echo.
echo [3/3] 完成！
echo EXE 文件位于: dist\CountdownTimer.exe
echo.
pause
