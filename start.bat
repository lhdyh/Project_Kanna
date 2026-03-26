@echo off
title Project Kanna - 核心启动终端
cd /d "%~dp0"

echo ==========================================
echo      Project Kanna 栞那计划
echo      系统初始化与自检序列...
echo ==========================================

rem 智能寻找 Python 引擎
set PYTHON_CMD=

py -3.9 -V >nul 2>&1
if %errorlevel% equ 0 set PYTHON_CMD=py -3.9& goto :found_python

py -3 -V >nul 2>&1
if %errorlevel% equ 0 set PYTHON_CMD=py -3& goto :found_python

python -V >nul 2>&1
if %errorlevel% equ 0 set PYTHON_CMD=python& goto :found_python

color 0C
echo [致命错误] 未能在您的电脑上找到 Python 环境！
echo 请前往 https://www.python.org/ 下载安装 Python 3.9。
echo 安装时请务必勾选 Add Python to PATH！
pause
exit

:found_python
echo [系统] 成功匹配到 Python 引擎: %PYTHON_CMD%

rem 检查虚拟环境是否存在，如果存在直接跳过去激活
if exist venv\ goto :activate_venv

echo [系统] 初次启动，正在为您构建专属的 Python 虚拟环境...
%PYTHON_CMD% -m venv venv
if %errorlevel% neq 0 goto :venv_error
echo [系统] 虚拟环境构建完成！
goto :activate_venv

:venv_error
color 0C
echo [错误] 虚拟环境构建失败！请检查 Python 安装状态。
pause
exit

:activate_venv
call venv\Scripts\activate

rem 检查依赖文件是否存在
if not exist requirements.txt goto :skip_req
echo [系统] 正在核对并安装核心依赖库 - 使用清华镜像源加速...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple -q
goto :start_app

:skip_req
echo [警告] 未找到 requirements.txt，跳过依赖安装。

:start_app
echo [系统] 依赖核对完毕。正在启动主程序...
echo ==========================================
python main.py

pause