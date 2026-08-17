"""
一键打包：生成可单独分发的 ConverterApp.exe（内含 converter_app.exe + users.json）
运行后把 release/ 整个文件夹拷给用户即可。
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
RELEASE = os.path.join(ROOT, "release")


def run(cmd):
    print(">", " ".join(cmd))
    subprocess.check_call(cmd, cwd=ROOT)


def main():
    os.chdir(ROOT)

    # 1) 先打转换器
    print("\n=== Building converter_app.exe ===")
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "converter_app.spec"])

    converter = os.path.join(DIST, "converter_app.exe")
    if not os.path.exists(converter):
        raise SystemExit("converter_app.exe 未生成，打包中止")

    # 确保有默认用户库可打进主程序
    users = os.path.join(DIST, "users.json")
    if not os.path.exists(users):
        default_users = {
            "admin": {
                "password": "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9",  # admin123
                "register_date": "2025-05-08 10:02:41",
                "last_login": None,
                "is_admin": True,
            }
        }
        import json
        with open(users, "w", encoding="utf-8") as f:
            json.dump(default_users, f, indent=4)

    # 2) 再打主程序（会把 converter + users 作为 datas 打进去）
    print("\n=== Building ConverterApp.exe (with bundled files) ===")
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "main.spec"])

    main_exe = os.path.join(DIST, "ConverterApp.exe")
    if not os.path.exists(main_exe):
        raise SystemExit("ConverterApp.exe 未生成，打包中止")

    # 3) 整理 release 目录（只需这一个 exe；首次运行会自动释放 users.json）
    if os.path.exists(RELEASE):
        shutil.rmtree(RELEASE)
    os.makedirs(RELEASE, exist_ok=True)
    shutil.copy2(main_exe, os.path.join(RELEASE, "ConverterApp.exe"))

    # 额外放一份说明
    readme = os.path.join(RELEASE, "使用说明.txt")
    with open(readme, "w", encoding="utf-8") as f:
        f.write(
            "ConverterApp 使用说明\n"
            "====================\n"
            "1. 双击 ConverterApp.exe 即可运行（无需安装 Python）。\n"
            "2. 转换器已内置在主程序中；users.json 会在首次运行时自动生成到同目录。\n"
            "3. 默认管理员账号：admin / admin123\n"
            "4. 普通用户登录后会打开格式转换工具。\n"
            "5. Word → PDF 需要本机安装 Microsoft Word。\n"
            "6. 分发时拷贝整个 release 文件夹，或只拷贝 ConverterApp.exe 也可以。\n"
        )

    print("\n完成！可分发目录：", RELEASE)
    print("主程序：", os.path.join(RELEASE, "ConverterApp.exe"))


if __name__ == "__main__":
    main()
