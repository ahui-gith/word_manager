# package_fixed.py
import os
import shutil
import subprocess
import sys


def main():
    print("=== 单词管理器打包工具（修复版）===")

    # 检查必要的库
    required_packages = ['pyinstaller']
    for package in required_packages:
        try:
            if package == 'pyinstaller':
                import PyInstaller
            print(f"✓ {package} 已安装")
        except ImportError:
            print(f"✗ {package} 未安装，正在安装...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✓ {package} 安装成功")
            except subprocess.CalledProcessError:
                print(f"✗ {package} 安装失败")
                return False

    # 确保单词文件存在
    if not os.path.exists("words.txt"):
        print("创建空的单词文件...")
        with open("words.txt", "w", encoding="utf-8") as f:
            f.write("apple:苹果\nbanana:香蕉\ncomputer:电脑\n")

    # 执行打包
    print("开始打包...")

    # 使用 PyInstaller 打包，确保包含数据文件
    cmd = [
        'pyinstaller',
        '--onefile',
        '--windowed',
        '--clean',
        '--noconfirm',
        '--add-data=words.txt;.',  # 确保包含数据文件
        '--name=单词管理器',
        'main.py'
    ]

    try:
        subprocess.check_call(cmd)
        print("✓ 打包成功！")
    except subprocess.CalledProcessError as e:
        print(f"✗ 打包失败: {e}")
        return False

    # 手动复制单词文件到输出目录（双重保险）
    output_dir = "dist"
    if os.path.exists("words.txt"):
        shutil.copy2("words.txt", os.path.join(output_dir, "words.txt"))
        print("✓ 已复制 words.txt 到输出目录")

    # 创建一个测试脚本，验证文件路径
    create_test_script(output_dir)

    print(f"\n打包完成！")
    print(f"可执行文件位置: {output_dir}/单词管理器.exe")
    print(f"单词文件位置: {output_dir}/words.txt")
    print("\n使用说明:")
    print("1. 将整个 dist 文件夹移动到任何位置")
    print("2. 确保 单词管理器.exe 和 words.txt 在同一目录")
    print("3. 双击运行 单词管理器.exe")

    return True


def create_test_script(output_dir):
    """创建一个测试脚本，验证文件路径"""
    test_script = """
import os
import sys

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

base_path = get_base_path()
words_path = os.path.join(base_path, "words.txt")

print(f"程序路径: {sys.executable if getattr(sys, 'frozen', False) else __file__}")
print(f"基础路径: {base_path}")
print(f"单词文件路径: {words_path}")
print(f"单词文件存在: {os.path.exists(words_path)}")

if os.path.exists(words_path):
    with open(words_path, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"单词文件内容: {content}")
else:
    print("单词文件不存在！")

input("按回车键退出...")
"""

    with open(os.path.join(output_dir, "test_path.py"), "w", encoding="utf-8") as f:
        f.write(test_script)

    print("✓ 已创建路径测试脚本: dist/test_path.py")


if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 所有操作完成！")
    else:
        print("\n❌ 操作失败，请检查错误信息")

    input("按回车键退出...")