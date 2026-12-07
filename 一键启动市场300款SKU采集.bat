@echo off
chcp 65001 >nul
title 天猫最新30天市场TOP300床垫 1.8m SKU 平台到手价极速采集助手
color 0b

:MENU
cls
echo =======================================================================
echo     天猫最新 30 天市场 TOP 300 床垫 1.8米全量 SKU 到手价极速采集助手
echo =======================================================================
echo.
echo   [1] 检查当前天猫登录态 (沿用当前登录的账号)
echo   [2] 换号重新登录 (清空旧账号，扫码登录有权限的新账号)
echo   [3] 启动全自动极速采集 300 款 (断点续传模式：跳过已采集款式)
echo   [4] 崭新全自动极速采集 300 款 (自动安全备份上一期旧数据，从第1款全新开始)
echo   [5] 测试模式：强制采集前 5 款验证效果 (不跳过)
echo   [6] 重新从生意参谋报表提取 300 款商品真实 ID (extract_sycm_300_catalog.py)
echo   [7] 🎯 一键将采集数据精准分类并打开交互式分析大屏！
echo   [0] 退出
echo.
echo =======================================================================
set /p opt=请输入选项 [1/2/3/4/5/6/7/0]: 

if "%opt%"=="1" goto LOGIN_KEEP
if "%opt%"=="2" goto LOGIN_CLEAN
if "%opt%"=="3" goto CRAWL_RESUME
if "%opt%"=="4" goto CRAWL_RESET
if "%opt%"=="5" goto CRAWL_TEST
if "%opt%"=="6" goto CATALOG
if "%opt%"=="7" goto BUILD_DASHBOARD
if "%opt%"=="0" exit
goto MENU

:LOGIN_KEEP
echo.
echo 正在检查当前登录态...
python login_tmall_drission.py
echo.
echo 按任意键返回主菜单...
pause >nul
goto MENU

:LOGIN_CLEAN
echo.
echo 正在清理旧账号并打开天猫登录页，请准备好有权限的新账号扫码...
python login_tmall_drission.py --clean
echo.
echo 按任意键返回主菜单...
pause >nul
goto MENU

:CRAWL_RESUME
echo.
echo 正在加载本地保存的登录态，开始全自动巡航采集（断点续传）...
python crawl_market_300_18m_skus.py
echo.
echo 采集完毕！按任意键返回主菜单...
pause >nul
goto MENU

:CRAWL_RESET
echo.
echo 正在自动备份旧数据，重新开始全量采集 9 月份 TOP 300 款床垫 1.8m SKU 到手价...
python crawl_market_300_18m_skus.py --reset
echo.
echo 采集完毕！按任意键返回主菜单...
pause >nul
goto MENU

:CRAWL_TEST
echo.
echo 正在测试采集前 5 款商品（强制刷新）...
python crawl_market_300_18m_skus.py --limit 5 --force
echo.
echo 测试完毕！按任意键返回主菜单...
pause >nul
goto MENU

:CATALOG
echo.
echo 正在从生意参谋报表穿透提取 300 款商品 ID...
python extract_sycm_300_catalog.py
echo.
echo 商品目录更新完毕！按任意键返回主菜单...
pause >nul
goto MENU

:BUILD_DASHBOARD
echo.
echo 正在将最新采集的 300 款商品精准校对分类并注入 HTML 大屏...
python update_dashboard_with_clean_classification.py
echo.
echo 正在打开交互式分析大屏...
start "" "床垫300款排名与SKU价格交互分析大屏.html"
echo.
echo 大屏已在浏览器中启动！按任意键返回主菜单...
pause >nul
goto MENU
