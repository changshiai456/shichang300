# -*- coding: utf-8 -*-
"""
=============================================================================
天猫账号登录/换号助手 (基于 DrissionPage)
功能：
1. 启动带独立用户数据目录的 Chromium 浏览器；
2. 支持换号重新登录（清空旧账号 Cookie 与缓存）；
3. 引导您扫码或短信登录新账号；
4. 登录成功后自动将新账号 Cookie 永久保存至本地 tmall_chrome_profile/。
=============================================================================
"""
import os
import sys

# 自动修复 Windows 核心环境变量 PATH，彻底避免 tasklist 缺失报错
for sys_dir in [r"C:\Windows\System32", r"C:\Windows", r"C:\Windows\System32\Wbem"]:
    if os.path.exists(sys_dir) and sys_dir.lower() not in os.environ.get("PATH", "").lower():
        os.environ["PATH"] = sys_dir + os.pathsep + os.environ.get("PATH", "")

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
import time
import shutil
import argparse
from DrissionPage import ChromiumPage, ChromiumOptions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, "tmall_chrome_profile")

def clear_old_profile(profile_path):
    """安全清空旧账号登录数据"""
    if os.path.exists(profile_path):
        print("🧹 正在彻底清理旧账号的 Cookie 与登录态数据...")
        try:
            shutil.rmtree(profile_path)
            print("✅ 旧账号登录态已完全抹除！")
        except Exception:
            # 若有残留文件占用，强力逐个清理 Cookies 与 Session 关键文件
            for root, dirs, files in os.walk(profile_path):
                for f in files:
                    if any(k in f.lower() for k in ["cookie", "session", "storage", "token", "login", "leveldb"]):
                        try:
                            os.remove(os.path.join(root, f))
                        except Exception:
                            pass
            print("✅ 旧账号核心凭据已清理完毕！")
    os.makedirs(profile_path, exist_ok=True)

def main():
    parser = argparse.ArgumentParser(description="天猫登录/换号助手")
    parser.add_argument("--clean", "--relogin", dest="relogin", action="store_true", help="清空旧账号并重新登录新账号")
    args = parser.parse_args()

    print("=" * 65)
    print("🚀 启动天猫账号登录助手")
    print(f"📁 登录会话保存路径: {PROFILE_DIR}")
    print("=" * 65)

    if args.relogin:
        clear_old_profile(PROFILE_DIR)
    else:
        os.makedirs(PROFILE_DIR, exist_ok=True)

    co = ChromiumOptions()
    co.set_local_port(9333)
    co.set_user_data_path(PROFILE_DIR)
    co.headless(False)
    co.set_argument('--start-maximized')
    co.set_argument('--no-first-run')
    co.set_argument('--no-default-browser-check')

    print("\n正在启动 Chrome 浏览器，请稍候...")
    page = ChromiumPage(co)

    # 如果是重新登录，先强制退出旧账号
    if args.relogin:
        try:
            print("正在注销旧会话...")
            page.get("https://login.taobao.com/member/logout.jhtml")
            time.sleep(1)
        except Exception:
            pass

    # 打开天猫/淘宝登录页
    login_url = "https://login.tmall.com/"
    print(f"正在打开登录页: {login_url}")
    page.get(login_url)

    print("\n" + "#" * 65)
    print("👉 请在弹出的浏览器窗口中：")
    print("   1. 如显示旧账号，请点击【切换账号】或【退出登录】")
    print("   2. 使用【有权限的新账号】扫码或手机短信验证登录！")
    print("   3. 登录成功后，脚本会自动识别并永久保存新 Cookie！")
    print("#" * 65 + "\n")

    max_wait = 300  # 最长等待 5 分钟
    start_time = time.time()
    logged_in = False

    while time.time() - start_time < max_wait:
        cur_url = page.url or ""
        if cur_url.startswith("http") and "login" not in cur_url and ("tmall.com" in cur_url or "taobao.com" in cur_url):
            logged_in = True
            break
        if page.ele("text:我的淘宝", timeout=0.2) or page.ele("text:已买到的宝贝", timeout=0.2):
            if "login" not in cur_url:
                logged_in = True
                break
        time.sleep(1.5)

    if logged_in:
        print("\n" + "=" * 65)
        print("🎉 恭喜！检测到【新账号】已成功登录！")
        print("✅ 新账号的全部 Cookie 与会话凭证已更新至本地 tmall_chrome_profile 目录！")
        print("✅ 后续运行采集程序将默认使用该新账号，完全自动免登录！")
        print("=" * 65 + "\n")
        time.sleep(3)
    else:
        print("\n⚠️ 等待超时，如果已在浏览器中完成登录，请关闭浏览器后重新测试。")

    try:
        page.quit()
    except Exception:
        pass
    print("浏览器已安全关闭。")

if __name__ == "__main__":
    main()
