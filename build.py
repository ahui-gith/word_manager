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

    # 创建默认配置文件（可选）
    if not os.path.exists("config.json"):
        print("创建默认配置文件...")
        default_config = {
            "nav_font_size": 20,
            "detail_font_size": 20,
            "tts_rate": 150,
            "tts_volume": 0.8,
            "tts_voice_id": None
        }
        import json
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(default_config, f, indent=4, ensure_ascii=False)

    # 执行打包
    print("开始打包...")

    # 使用 PyInstaller 打包，确保包含数据文件
    cmd = [
        'pyinstaller',
        '--onefile',
        '--windowed',
        '--clean',
        '--noconfirm',
        '--add-data=words.txt;.',  # 包含单词文件
        '--add-data=config.json;.',  # 包含配置文件（如果存在）
        '--name=单词管理器',
        '--icon=icon.ico',  # 如果有图标文件的话
        'main.py'
    ]

    # 如果图标文件不存在，移除图标参数
    if not os.path.exists("icon.ico"):
        cmd.remove('--icon=icon.ico')
        print("⚠ 未找到图标文件，跳过图标设置")

    try:
        subprocess.check_call(cmd)
        print("✓ 打包成功！")
    except subprocess.CalledProcessError as e:
        print(f"✗ 打包失败: {e}")
        return False

    # 手动复制必要的文件到输出目录（双重保险）
    output_dir = "dist"
    files_to_copy = ["words.txt"]

    # 如果存在配置文件，也复制一份
    if os.path.exists("config.json"):
        files_to_copy.append("config.json")

    for file in files_to_copy:
        if os.path.exists(file):
            shutil.copy2(file, os.path.join(output_dir, file))
            print(f"✓ 已复制 {file} 到输出目录")

    # 创建一个测试脚本，验证文件路径和设置持久化
    create_test_script(output_dir)

    # 创建使用说明文件
    create_readme(output_dir)

    print(f"\n打包完成！")
    print(f"可执行文件位置: {output_dir}/单词管理器.exe")
    print(f"单词文件位置: {output_dir}/words.txt")
    if os.path.exists("config.json"):
        print(f"配置文件位置: {output_dir}/config.json")
    print("\n使用说明:")
    print("1. 将整个 dist 文件夹移动到任何位置")
    print("2. 确保 单词管理器.exe 和 words.txt 在同一目录")
    print("3. 双击运行 单词管理器.exe")
    print("4. 设置会自动保存到 config.json 文件中")

    return True


def create_test_script(output_dir):
    """创建一个测试脚本，验证文件路径和设置功能"""
    test_script = """
import os
import sys
import json

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

base_path = get_base_path()
words_path = os.path.join(base_path, "words.txt")
config_path = os.path.join(base_path, "config.json")

print("=== 文件路径测试 ===")
print(f"程序路径: {sys.executable if getattr(sys, 'frozen', False) else __file__}")
print(f"基础路径: {base_path}")
print(f"单词文件路径: {words_path}")
print(f"配置文件路径: {config_path}")
print(f"单词文件存在: {os.path.exists(words_path)}")
print(f"配置文件存在: {os.path.exists(config_path)}")

if os.path.exists(words_path):
    with open(words_path, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"单词文件内容预览: {content[:100]}...")
else:
    print("单词文件不存在！")

if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
    print(f"配置文件内容: {config}")
else:
    print("配置文件不存在！")

print("\\n=== 设置持久化测试 ===")
# 模拟设置更改
test_config = {
    'nav_font_size': 20,
    'detail_font_size': 20,
    'tts_rate': 150,
    'tts_volume': 0.8,
    'tts_voice_id': None
}

try:
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=4, ensure_ascii=False)
    print("✓ 设置保存成功")

    with open(config_path, 'r', encoding='utf-8') as f:
        loaded_config = json.load(f)
    print(f"✓ 设置读取成功: {loaded_config}")

    # 清理测试文件
    if os.path.exists(config_path):
        os.remove(config_path)
        print("✓ 测试文件已清理")

except Exception as e:
    print(f"✗ 设置测试失败: {e}")

input("按回车键退出...")
"""

    with open(os.path.join(output_dir, "test_path.py"), "w", encoding="utf-8") as f:
        f.write(test_script)

    print("✓ 已创建路径测试脚本: dist/test_path.py")


def create_readme(output_dir):
    """创建使用说明文件"""
    readme_content = """
# 单词管理器 - 使用说明

## 功能特点
- 单词查询、列表展示、学习模式
- 添加单个或批量单词
- 语音朗读功能
- 字体大小自定义
- 设置持久化（重启后保持）

## 文件说明
- `单词管理器.exe` - 主程序
- `words.txt` - 单词库文件（可编辑）
- `config.json` - 配置文件（自动生成）

## 使用说明
1. 双击运行 `单词管理器.exe`
2. 程序会自动创建 `config.json` 文件保存您的设置
3. 您可以在设置页面调整字体大小、语音设置等
4. 所有设置会自动保存，下次启动时自动加载

## 注意事项
- 请勿删除 `words.txt` 文件，否则单词数据会丢失
- `config.json` 文件会自动生成，无需手动编辑
- 如果遇到问题，可以删除 `config.json` 文件重置设置

## 技术支持
如有问题，请联系开发者或查看帮助页面。
"""

    with open(os.path.join(output_dir, "使用说明.txt"), "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("✓ 已创建使用说明文件: dist/使用说明.txt")


if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 所有操作完成！")
    else:
        print("\n❌ 操作失败，请检查错误信息")

    input("按回车键退出...")