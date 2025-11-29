import sys
import os
import random
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QLineEdit,
                             QListWidget, QListWidgetItem, QTextEdit, QComboBox,
                             QFrame, QMessageBox, QFileDialog, QStackedWidget,
                             QSlider, QGroupBox, QTextBrowser)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QFont, QIcon, QDesktopServices
import pyttsx3


def get_base_path():
    """获取程序的基础路径"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe，使用exe所在目录
        return os.path.dirname(sys.executable)
    else:
        # 如果是脚本，使用脚本所在目录
        return os.path.dirname(os.path.abspath(__file__))


class AppSettings:
    """应用程序设置管理类"""

    def __init__(self):
        # 配置文件路径
        self.config_file = os.path.join(get_base_path(), "config.json")

        # 默认设置
        self.nav_font_size = 20  # 导航栏、按钮、提示文字等
        self.detail_font_size = 20  # 列表、详情等
        self.tts_rate = 150  # 默认语速
        self.tts_volume = 0.8  # 默认音量
        self.tts_voice_id = None  # 默认语音ID

        # 加载保存的设置
        self.load_settings()

    def load_settings(self):
        """从配置文件加载设置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)

                # 加载字体设置
                if 'nav_font_size' in config:
                    self.nav_font_size = config['nav_font_size']
                if 'detail_font_size' in config:
                    self.detail_font_size = config['detail_font_size']

                # 加载TTS设置
                if 'tts_rate' in config:
                    self.tts_rate = config['tts_rate']
                if 'tts_volume' in config:
                    self.tts_volume = config['tts_volume']
                if 'tts_voice_id' in config:
                    self.tts_voice_id = config['tts_voice_id']

                print(f"成功加载配置文件: {self.config_file}")
            else:
                print("配置文件不存在，使用默认设置")
        except Exception as e:
            print(f"加载配置文件出错: {e}")

    def save_settings(self):
        """保存设置到配置文件"""
        try:
            config = {
                'nav_font_size': self.nav_font_size,
                'detail_font_size': self.detail_font_size,
                'tts_rate': self.tts_rate,
                'tts_volume': self.tts_volume,
                'tts_voice_id': self.tts_voice_id
            }

            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)

            print(f"成功保存设置到: {self.config_file}")
            return True
        except Exception as e:
            print(f"保存设置出错: {e}")
            return False

    def apply_theme(self):
        """应用主题设置"""
        stylesheet = f"""
            QPushButton {{
                font-size: {self.nav_font_size}px;
            }}
            QLineEdit, QTextEdit, QComboBox {{
                font-size: {self.nav_font_size}px;
            }}
            QListWidget {{
                font-size: {self.detail_font_size}px;
            }}
        """
        QApplication.instance().setStyleSheet(stylesheet)

    def update_all_fonts(self, main_window):
        """更新所有页面的字体"""
        # 更新搜索页面
        if hasattr(main_window, 'search_page'):
            main_window.search_page.update_fonts(self)

        # 更新列表页面
        if hasattr(main_window, 'list_page'):
            main_window.list_page.update_fonts(self)

        # 更新学习页面
        if hasattr(main_window, 'study_page'):
            main_window.study_page.update_fonts(self)

        # 更新添加页面
        if hasattr(main_window, 'add_page'):
            main_window.add_page.update_fonts(self)

        # 更新设置页面
        if hasattr(main_window, 'settings_page'):
            main_window.settings_page.update_fonts(self)

        # 更新帮助页面
        if hasattr(main_window, 'help_page'):
            main_window.help_page.update_fonts(self)


class WordManager:
    """单词管理核心类"""

    def __init__(self, filename="words.txt"):
        # 使用绝对路径，确保文件在exe同目录
        base_path = get_base_path()
        self.filename = os.path.join(base_path, filename)
        self.words = {}
        self.load_words()

    def load_words(self):
        """从文件加载单词"""
        # 确保目录存在
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)

        if not os.path.exists(self.filename):
            # 如果文件不存在，创建空文件
            try:
                with open(self.filename, 'w', encoding='utf-8') as f:
                    pass
                print(f"创建新的单词文件: {self.filename}")
            except Exception as e:
                print(f"创建单词文件出错: {e}")
            return

        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and ':' in line:
                        english, chinese = line.split(':', 1)
                        self.words[english.strip()] = chinese.strip()
            print(f"成功加载 {len(self.words)} 个单词")
        except Exception as e:
            print(f"加载单词文件出错: {e}")

    def save_words(self):
        """保存单词到文件"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.filename), exist_ok=True)

            with open(self.filename, 'w', encoding='utf-8') as f:
                for english, chinese in self.words.items():
                    f.write(f"{english}:{chinese}\n")
            print(f"成功保存 {len(self.words)} 个单词到: {self.filename}")
            return True
        except Exception as e:
            print(f"保存单词文件出错: {e}")
            return False

    def search_word(self, keyword):
        """搜索单词 - 模糊匹配"""
        keyword = keyword.lower().strip()
        results = []
        for english, chinese in self.words.items():
            if keyword in english.lower() or keyword in chinese.lower():
                results.append((english, chinese))
        return results

    def add_word(self, english, chinese):
        """添加单词"""
        english = english.strip()
        chinese = chinese.strip()
        if english and chinese:
            self.words[english] = chinese
            return self.save_words()
        return False

    def get_all_words(self):
        """获取所有单词"""
        return list(self.words.items())

    def get_sorted_words(self):
        """获取按字母顺序排序的单词"""
        words = self.get_all_words()
        return sorted(words, key=lambda x: x[0].lower())

    def reload_words(self):
        """重新加载单词"""
        self.words.clear()
        self.load_words()


class TTSManager:
    """语音合成管理器"""

    def __init__(self, app_settings):
        self.engine = pyttsx3.init()
        self.app_settings = app_settings

        # 使用保存的设置
        self.rate = app_settings.tts_rate
        self.volume = app_settings.tts_volume
        self.update_voice_settings()

        # 设置语音
        if app_settings.tts_voice_id:
            try:
                self.engine.setProperty('voice', app_settings.tts_voice_id)
            except Exception as e:
                print(f"设置语音出错: {e}")

    def update_voice_settings(self):
        """更新语音设置"""
        self.engine.setProperty('rate', self.rate)
        self.engine.setProperty('volume', self.volume)

    def set_rate(self, rate):
        """设置语速"""
        self.rate = rate
        self.update_voice_settings()
        # 保存设置
        self.app_settings.tts_rate = rate
        self.app_settings.save_settings()

    def set_volume(self, volume):
        """设置音量"""
        self.volume = volume
        self.update_voice_settings()
        # 保存设置
        self.app_settings.tts_volume = volume
        self.app_settings.save_settings()

    def speak(self, text):
        """朗读文本"""
        self.engine.say(text)
        self.engine.runAndWait()

    def get_available_voices(self):
        """获取可用的语音列表"""
        voices = self.engine.getProperty('voices')
        return voices

    def set_voice(self, voice_id):
        """设置语音"""
        self.engine.setProperty('voice', voice_id)
        # 保存设置
        self.app_settings.tts_voice_id = voice_id
        self.app_settings.save_settings()

    def get_current_settings(self):
        """获取当前设置"""
        return {
            'rate': self.rate,
            'volume': self.volume,
            'voice': self.engine.getProperty('voice')
        }


class SearchPage(QWidget):
    def __init__(self, word_manager, tts_manager, app_settings):
        super().__init__()
        self.word_manager = word_manager
        self.tts_manager = tts_manager
        self.app_settings = app_settings
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 搜索框
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入英文或中文进行搜索...")
        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.search_input.setMinimumHeight(40)

        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_words)
        search_btn.setMinimumHeight(40)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)

        # 结果显示区域
        result_layout = QHBoxLayout()

        # 左侧列表
        self.word_list = QListWidget()
        self.word_list.itemClicked.connect(self.on_word_selected)
        self.word_list.setMaximumWidth(300)

        # 右侧详情
        detail_layout = QVBoxLayout()
        self.word_label = QLabel("选择单词查看详情")
        self.meaning_label = QLabel("")
        self.meaning_label.setWordWrap(True)

        speak_btn = QPushButton("🔊 朗读单词")
        speak_btn.clicked.connect(self.speak_word)
        speak_btn.setMinimumHeight(35)

        detail_layout.addWidget(self.word_label)
        detail_layout.addWidget(self.meaning_label)
        detail_layout.addStretch()
        detail_layout.addWidget(speak_btn)

        result_layout.addWidget(self.word_list)
        result_layout.addLayout(detail_layout)

        # 添加到主布局
        layout.addLayout(search_layout)
        layout.addLayout(result_layout)

        self.setLayout(layout)
        self.current_word = ""

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 详情区域使用detail_font_size
        self.word_label.setStyleSheet(f"font-size: {app_settings.detail_font_size}px; font-weight: bold;")
        self.meaning_label.setStyleSheet(f"font-size: {app_settings.detail_font_size}px;")

    def on_search_text_changed(self):
        """实时搜索"""
        self.search_words()

    def search_words(self):
        """执行搜索"""
        keyword = self.search_input.text().strip()
        self.word_list.clear()

        if keyword:
            results = self.word_manager.search_word(keyword)
            for english, chinese in results:
                item = QListWidgetItem(f"{english} - {chinese}")
                item.setData(Qt.UserRole, (english, chinese))
                self.word_list.addItem(item)

    def on_word_selected(self, item):
        """单词被选中"""
        english, chinese = item.data(Qt.UserRole)
        self.word_label.setText(english)
        self.meaning_label.setText(chinese)
        self.current_word = english

    def speak_word(self):
        """朗读单词"""
        if self.current_word:
            self.tts_manager.speak(self.current_word)


class ListPage(QWidget):
    def __init__(self, word_manager, tts_manager, app_settings):
        super().__init__()
        self.word_manager = word_manager
        self.tts_manager = tts_manager
        self.app_settings = app_settings
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 控制栏
        control_layout = QHBoxLayout()

        self.display_mode_label = QLabel("显示模式:")

        self.display_combo = QComboBox()
        self.display_combo.addItems(["显示英文和中文", "只显示英文", "只显示中文"])
        self.display_combo.currentTextChanged.connect(self.refresh_list)

        refresh_btn = QPushButton("刷新列表")
        refresh_btn.clicked.connect(self.refresh_list)

        control_layout.addWidget(self.display_mode_label)
        control_layout.addWidget(self.display_combo)
        control_layout.addStretch()
        control_layout.addWidget(refresh_btn)

        # 单词列表
        self.word_list = QListWidget()
        self.word_list.itemClicked.connect(self.on_word_selected)

        # 详情区域
        detail_layout = QVBoxLayout()
        self.word_label = QLabel("点击单词查看详情")
        self.meaning_label = QLabel("")
        self.meaning_label.setWordWrap(True)

        speak_btn = QPushButton("🔊 朗读单词")
        speak_btn.clicked.connect(self.speak_word)
        speak_btn.setMinimumHeight(35)

        detail_layout.addWidget(self.word_label)
        detail_layout.addWidget(self.meaning_label)
        detail_layout.addStretch()
        detail_layout.addWidget(speak_btn)

        # 主内容区域
        content_layout = QHBoxLayout()
        content_layout.addWidget(self.word_list, 2)
        content_layout.addLayout(detail_layout, 1)

        # 添加到主布局
        layout.addLayout(control_layout)
        layout.addLayout(content_layout)

        self.setLayout(layout)
        self.current_word = ""

        # 初始加载列表
        self.refresh_list()

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 提示文字使用nav_font_size
        self.display_mode_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")

        # 详情区域使用detail_font_size
        self.word_label.setStyleSheet(f"font-size: {app_settings.detail_font_size}px; font-weight: bold;")
        self.meaning_label.setStyleSheet(f"font-size: {app_settings.detail_font_size}px;")

    def refresh_list(self):
        """刷新单词列表"""
        self.word_list.clear()
        words = self.word_manager.get_sorted_words()
        display_mode = self.display_combo.currentText()

        for english, chinese in words:
            if display_mode == "显示英文和中文":
                item_text = f"{english} - {chinese}"
            elif display_mode == "只显示英文":
                item_text = english
            else:  # 只显示中文
                item_text = chinese

            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, (english, chinese))
            self.word_list.addItem(item)

    def on_word_selected(self, item):
        """单词被选中"""
        english, chinese = item.data(Qt.UserRole)
        display_mode = self.display_combo.currentText()

        if display_mode == "只显示英文":
            self.word_label.setText(english)
            self.meaning_label.setText(chinese)
        elif display_mode == "只显示中文":
            self.word_label.setText(chinese)
            self.meaning_label.setText(english)
        else:
            self.word_label.setText(english)
            self.meaning_label.setText(chinese)

        self.current_word = english

    def speak_word(self):
        """朗读单词"""
        if self.current_word:
            self.tts_manager.speak(self.current_word)


class StudyPage(QWidget):
    def __init__(self, word_manager, tts_manager, app_settings):
        super().__init__()
        self.word_manager = word_manager
        self.tts_manager = tts_manager
        self.app_settings = app_settings
        self.words = self.word_manager.get_all_words()
        self.current_index = 0
        self.show_english = True
        self.init_ui()
        self.setFocusPolicy(Qt.StrongFocus)  # 允许接收键盘事件

    def init_ui(self):
        layout = QVBoxLayout()

        # 控制栏
        control_layout = QHBoxLayout()

        self.mode_label = QLabel("学习模式:")

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["英→中", "中→英", "混合模式"])
        self.mode_combo.currentTextChanged.connect(self.change_mode)

        control_layout.addWidget(self.mode_label)
        control_layout.addWidget(self.mode_combo)
        control_layout.addStretch()

        # 单词显示区域
        self.word_frame = QFrame()
        self.word_frame.setStyleSheet("""
            QFrame {
                background-color: #E0FFFF;
                border: 2px solid #ddd;
                border-radius: 10px;
                margin: 20px;
            }
        """)
        word_layout = QVBoxLayout()

        self.word_label = QLabel("点击显示答案")
        self.word_label.setAlignment(Qt.AlignCenter)
        self.word_label.mousePressEvent = self.toggle_display

        self.meaning_label = QLabel("")
        self.meaning_label.setAlignment(Qt.AlignCenter)
        self.meaning_label.setWordWrap(True)
        self.meaning_label.hide()

        word_layout.addWidget(self.word_label)
        word_layout.addWidget(self.meaning_label)
        self.word_frame.setLayout(word_layout)

        # 操作按钮
        button_layout = QHBoxLayout()
        prev_btn = QPushButton("上一个")
        next_btn = QPushButton("下一个")
        random_btn = QPushButton("随机")
        speak_btn = QPushButton("🔊 朗读")

        prev_btn.clicked.connect(self.previous_word)
        next_btn.clicked.connect(self.next_word)
        random_btn.clicked.connect(self.random_word)
        speak_btn.clicked.connect(self.speak_word)

        button_layout.addWidget(prev_btn)
        button_layout.addWidget(next_btn)
        button_layout.addWidget(random_btn)
        button_layout.addStretch()
        button_layout.addWidget(speak_btn)

        # 进度显示
        self.progress_label = QLabel("0/0")
        self.progress_label.setAlignment(Qt.AlignCenter)

        # 添加到主布局
        layout.addLayout(control_layout)
        layout.addWidget(self.word_frame)
        layout.addLayout(button_layout)
        layout.addWidget(self.progress_label)

        self.setLayout(layout)

        # 显示第一个单词
        if self.words:
            self.show_word(0)
        else:
            self.word_label.setText("单词库为空")

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 提示文字使用nav_font_size
        self.mode_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.progress_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")

        # 详情区域使用detail_font_size
        self.word_label.setStyleSheet(
            f"font-size: {app_settings.detail_font_size + 8}px; font-weight: bold; padding: 40px;")
        self.meaning_label.setStyleSheet(
            f"font-size: {app_settings.detail_font_size + 8}px; color: black; padding: 20px;")

    def keyPressEvent(self, event):
        """键盘事件处理"""
        if not self.words:
            return

        if event.key() == Qt.Key_Left:
            self.previous_word()
        elif event.key() == Qt.Key_Right:
            self.next_word()
        elif event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            self.random_word()
        elif event.key() == Qt.Key_Control:
            self.speak_word()
        else:
            super().keyPressEvent(event)

    def change_mode(self, mode):
        """改变学习模式"""
        if mode == "英→中":
            self.show_english = True
        elif mode == "中→英":
            self.show_english = False
        else:  # 混合模式
            self.show_english = random.choice([True, False])

        if self.words:
            self.show_word(self.current_index)

    def show_word(self, index):
        """显示单词"""
        if 0 <= index < len(self.words):
            self.current_index = index
            english, chinese = self.words[index]

            if self.show_english:
                self.word_label.setText(english)
                self.meaning_label.setText(chinese)
                self.current_display = english
            else:
                self.word_label.setText(chinese)
                self.meaning_label.setText(english)
                self.current_display = chinese

            self.meaning_label.hide()
            self.update_progress()

    def toggle_display(self, event):
        """点击切换显示答案"""
        if self.words:
            if self.meaning_label.isVisible():
                self.meaning_label.hide()
            else:
                self.meaning_label.show()

    def speak_word(self):
        """朗读单词"""
        if self.words:
            english, chinese = self.words[self.current_index]
            word_to_speak = english if self.show_english else chinese
            self.tts_manager.speak(word_to_speak)

    def previous_word(self):
        """上一个单词"""
        if self.words:
            new_index = (self.current_index - 1) % len(self.words)
            self.show_word(new_index)

    def next_word(self):
        """下一个单词"""
        if self.words:
            new_index = (self.current_index + 1) % len(self.words)
            self.show_word(new_index)

    def random_word(self):
        """随机单词"""
        if self.words:
            new_index = random.randint(0, len(self.words) - 1)
            self.show_word(new_index)

    def update_progress(self):
        """更新进度显示"""
        if self.words:
            self.progress_label.setText(f"{self.current_index + 1}/{len(self.words)}")


class AddWordPage(QWidget):
    def __init__(self, word_manager, app_settings):
        super().__init__()
        self.word_manager = word_manager
        self.app_settings = app_settings
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 单个单词添加
        single_layout = QVBoxLayout()
        self.single_label = QLabel("添加单个单词:")
        single_layout.addWidget(self.single_label)

        input_layout = QHBoxLayout()
        self.english_input = QLineEdit()
        self.english_input.setPlaceholderText("英文单词")
        self.chinese_input = QLineEdit()
        self.chinese_input.setPlaceholderText("中文释义")

        input_layout.addWidget(self.english_input)
        input_layout.addWidget(self.chinese_input)

        add_btn = QPushButton("添加单词")
        add_btn.clicked.connect(self.add_single_word)

        single_layout.addLayout(input_layout)
        single_layout.addWidget(add_btn)

        # 批量添加
        batch_layout = QVBoxLayout()
        self.batch_label = QLabel("批量添加 (每行格式: 英文:中文):")
        batch_layout.addWidget(self.batch_label)

        self.batch_input = QTextEdit()
        self.batch_input.setPlaceholderText("输入多个单词，每行一个\n格式: apple:苹果\nbanana:香蕉\ncomputer:电脑")

        batch_btn_layout = QHBoxLayout()
        add_batch_btn = QPushButton("批量添加")
        clear_btn = QPushButton("清空")

        add_batch_btn.clicked.connect(self.add_batch_words)
        clear_btn.clicked.connect(self.clear_batch_input)

        batch_btn_layout.addWidget(add_batch_btn)
        batch_btn_layout.addWidget(clear_btn)

        batch_layout.addWidget(self.batch_input)
        batch_layout.addLayout(batch_btn_layout)

        # 文件操作
        file_layout = QHBoxLayout()
        reload_btn = QPushButton("重新加载单词文件")
        import_btn = QPushButton("导入单词文件")

        reload_btn.clicked.connect(self.reload_words)
        import_btn.clicked.connect(self.import_words)

        file_layout.addWidget(reload_btn)
        file_layout.addWidget(import_btn)

        # 添加到主布局
        layout.addLayout(single_layout)
        layout.addWidget(QLabel(""))  # 空行分隔
        layout.addLayout(batch_layout)
        layout.addWidget(QLabel(""))  # 空行分隔
        layout.addLayout(file_layout)

        self.setLayout(layout)

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 提示文字使用nav_font_size
        self.single_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.batch_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")

    def add_single_word(self):
        """添加单个单词"""
        english = self.english_input.text().strip()
        chinese = self.chinese_input.text().strip()

        if not english or not chinese:
            QMessageBox.warning(self, "输入错误", "请填写英文和中文!")
            return

        if self.word_manager.add_word(english, chinese):
            QMessageBox.information(self, "成功", f"成功添加单词: {english}")
            self.english_input.clear()
            self.chinese_input.clear()
        else:
            QMessageBox.warning(self, "错误", "添加单词失败!")

    def add_batch_words(self):
        """批量添加单词"""
        text = self.batch_input.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "输入错误", "请输入要添加的单词!")
            return

        lines = text.split('\n')
        success_count = 0

        for line in lines:
            line = line.strip()
            if line and ':' in line:
                parts = line.split(':', 1)
                english = parts[0].strip()
                chinese = parts[1].strip()
                if english and chinese:
                    if self.word_manager.add_word(english, chinese):
                        success_count += 1

        QMessageBox.information(self, "完成", f"成功添加 {success_count} 个单词")
        self.batch_input.clear()

    def clear_batch_input(self):
        """清空批量输入"""
        self.batch_input.clear()

    def reload_words(self):
        """重新加载单词"""
        self.word_manager.reload_words()
        QMessageBox.information(self, "完成", "已重新加载单词文件")

    def import_words(self):
        """导入单词文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择单词文件", "", "Text Files (*.txt)"
        )

        if file_path:
            # 这里可以添加文件导入逻辑
            # 简单实现：直接复制文件内容
            import shutil
            try:
                shutil.copy(file_path, "words.txt")
                self.word_manager.reload_words()
                QMessageBox.information(self, "成功", "单词文件导入成功!")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"导入失败: {e}")


class SettingsPage(QWidget):
    def __init__(self, tts_manager, app_settings, main_window):
        super().__init__()
        self.tts_manager = tts_manager
        self.app_settings = app_settings
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 标题 - 使用nav_font_size
        self.title = QLabel("设置")
        self.title.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title)

        # 字体设置 - 所有提示文字使用nav_font_size
        font_group = QGroupBox("字体大小设置")
        font_layout = QVBoxLayout()

        # 导航栏和按钮字体
        nav_font_layout = QHBoxLayout()
        self.nav_label = QLabel("导航栏和按钮字体:")
        nav_font_layout.addWidget(self.nav_label)

        self.nav_font_slider = QSlider(Qt.Horizontal)
        self.nav_font_slider.setMinimum(15)
        self.nav_font_slider.setMaximum(30)
        self.nav_font_slider.setValue(self.app_settings.nav_font_size)
        self.nav_font_slider.valueChanged.connect(self.on_nav_font_changed)
        self.nav_font_label = QLabel(f"{self.app_settings.nav_font_size} px")
        nav_font_layout.addWidget(self.nav_font_slider)
        nav_font_layout.addWidget(self.nav_font_label)

        # 列表和详情字体
        detail_font_layout = QHBoxLayout()
        self.detail_label = QLabel("列表和详情字体:")
        detail_font_layout.addWidget(self.detail_label)

        self.detail_font_slider = QSlider(Qt.Horizontal)
        self.detail_font_slider.setMinimum(15)
        self.detail_font_slider.setMaximum(30)
        self.detail_font_slider.setValue(self.app_settings.detail_font_size)
        self.detail_font_slider.valueChanged.connect(self.on_detail_font_changed)
        self.detail_font_label = QLabel(f"{self.app_settings.detail_font_size} px")
        detail_font_layout.addWidget(self.detail_font_slider)
        detail_font_layout.addWidget(self.detail_font_label)

        font_layout.addLayout(nav_font_layout)
        font_layout.addLayout(detail_font_layout)
        font_group.setLayout(font_layout)
        layout.addWidget(font_group)

        # 语音设置
        tts_group = QGroupBox("语音设置")
        tts_layout = QVBoxLayout()

        rate_layout = QHBoxLayout()
        self.rate_label = QLabel("语速:")
        rate_layout.addWidget(self.rate_label)

        self.rate_slider = QSlider(Qt.Horizontal)
        self.rate_slider.setMinimum(50)
        self.rate_slider.setMaximum(300)
        self.rate_slider.setValue(self.tts_manager.rate)
        self.rate_slider.valueChanged.connect(self.on_rate_changed)
        self.rate_value_label = QLabel(f"{self.tts_manager.rate} 字/分钟")
        rate_layout.addWidget(self.rate_slider)
        rate_layout.addWidget(self.rate_value_label)

        volume_layout = QHBoxLayout()
        self.volume_label = QLabel("音量:")
        volume_layout.addWidget(self.volume_label)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(int(self.tts_manager.volume * 100))
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        self.volume_value_label = QLabel(f"{int(self.tts_manager.volume * 100)}%")
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_value_label)

        tts_layout.addLayout(rate_layout)
        tts_layout.addLayout(volume_layout)
        tts_group.setLayout(tts_layout)
        layout.addWidget(tts_group)

        # 语音选择
        voice_group = QGroupBox("语音选择")
        voice_layout = QVBoxLayout()

        self.voice_combo = QComboBox()
        voices = self.tts_manager.get_available_voices()
        for voice in voices:
            self.voice_combo.addItem(voice.name, voice.id)

        if voices:
            self.voice_combo.currentIndexChanged.connect(self.on_voice_changed)

        voice_layout.addWidget(self.voice_combo)
        voice_group.setLayout(voice_layout)
        layout.addWidget(voice_group)

        # 测试按钮
        test_layout = QHBoxLayout()
        test_btn = QPushButton("测试语音")
        test_btn.clicked.connect(self.test_voice)
        test_layout.addWidget(test_btn)
        test_layout.addStretch()
        layout.addLayout(test_layout)

        # 添加弹性空间
        layout.addStretch()

        self.setLayout(layout)

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 标题使用nav_font_size（加粗）
        self.title.setStyleSheet(f"font-size: {app_settings.nav_font_size + 4}px; font-weight: bold; margin: 10px;")

        # 所有提示文字使用nav_font_size
        self.nav_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.nav_font_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.detail_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.detail_font_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.rate_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.rate_value_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.volume_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")
        self.volume_value_label.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")

        # 设置 QGroupBox 标题字体
        font_group_style = f"QGroupBox {{ font-size: {app_settings.nav_font_size}px; font-weight: bold; }}"
        # 获取所有 QGroupBox 并设置样式
        for group_box in self.findChildren(QGroupBox):
            group_box.setStyleSheet(font_group_style)

    def on_nav_font_changed(self, value):
        """导航栏字体改变"""
        self.app_settings.nav_font_size = value
        self.nav_font_label.setText(f"{value} px")
        self.app_settings.apply_theme()
        # 手动更新所有页面的字体
        self.app_settings.update_all_fonts(self.main_window)
        # 保存设置
        self.app_settings.save_settings()

    def on_detail_font_changed(self, value):
        """详情字体改变"""
        self.app_settings.detail_font_size = value
        self.detail_font_label.setText(f"{value} px")
        self.app_settings.apply_theme()
        # 手动更新所有页面的字体
        self.app_settings.update_all_fonts(self.main_window)
        # 保存设置
        self.app_settings.save_settings()

    def on_rate_changed(self, value):
        """语速改变"""
        self.tts_manager.set_rate(value)
        self.rate_value_label.setText(f"{value} 字/分钟")

    def on_volume_changed(self, value):
        """音量改变"""
        volume = value / 100.0
        self.tts_manager.set_volume(volume)
        self.volume_value_label.setText(f"{value}%")

    def on_voice_changed(self, index):
        """语音改变"""
        voice_id = self.voice_combo.currentData()
        self.tts_manager.set_voice(voice_id)

    def test_voice(self):
        """测试语音"""
        self.tts_manager.speak("这是一个语音测试，欢迎使用单词管理器")


class HelpPage(QWidget):
    def __init__(self, app_settings):
        super().__init__()
        self.app_settings = app_settings
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 标题 - 使用nav_font_size
        self.title = QLabel("单词管理器 - 使用帮助")
        self.title.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title)

        # 帮助内容 - 使用nav_font_size
        self.help_text = QTextBrowser()
        self.help_text.setOpenExternalLinks(True)
        self.help_text.setHtml("""
        <h2>功能说明</h2>
        <h3>查询</h3>
        <ul>
            <li>在搜索框中输入英文或中文进行模糊搜索</li>
            <li>点击搜索结果查看单词详情</li>
            <li>点击"朗读单词"按钮播放发音</li>
        </ul>

        <h3>列表</h3>
        <ul>
            <li>查看所有单词，按字母顺序排序</li>
            <li>可选择三种显示模式：显示英文和中文、只显示英文、只显示中文</li>
            <li>点击单词项查看另一种释义并播放发音</li>
        </ul>

        <h3>学习</h3>
        <ul>
            <li>三种学习模式：英→中、中→英、混合模式</li>
            <li>点击单词卡片显示/隐藏答案</li>
            <li>使用按钮或快捷键切换单词</li>
        </ul>

        <h3>添加</h3>
        <ul>
            <li>单个添加：输入英文和中文添加单词</li>
            <li>批量添加：按格式输入多个单词，每行一个</li>
            <li>导入文件：从其他文本文件导入单词</li>
        </ul>

        <h3>设置</h3>
        <ul>
            <li>字体大小：分别设置导航栏/按钮字体和列表/详情字体</li>
            <li>语音设置：调整语速和音量</li>
        </ul>

        <h2>版权说明</h2>
        <p>单词管理器 - 开源版</p>
        <p>版本: 1.1</p>
        <p>开发者: 阿辉</p>
        <p>© 2025 <a href="https://gitee.com/ahui-git/word_manager">ahui</a> 版权所有</p>
        """)

        layout.addWidget(self.help_text)
        self.setLayout(layout)

        # 初始应用字体
        self.update_fonts(self.app_settings)

    def update_fonts(self, app_settings):
        """更新字体大小"""
        # 标题使用nav_font_size（加粗）
        self.title.setStyleSheet(f"font-size: {app_settings.nav_font_size + 4}px; font-weight: bold; margin: 10px;")

        # 帮助内容使用nav_font_size
        self.help_text.setStyleSheet(f"font-size: {app_settings.nav_font_size}px;")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.app_settings = AppSettings()
        self.word_manager = WordManager()
        self.tts_manager = TTSManager(self.app_settings)
        self.setWindowTitle("单词管理器 - 开源版")
        self.setGeometry(100, 100, 900, 650)

        # 尝试设置窗口图标
        try:
            self.setWindowIcon(QIcon("icon.ico"))
        except:
            pass  # 如果图标文件不存在，忽略错误

        self.init_ui()

        # 在初始化完成后居中窗口
        self.center_window()

    def center_window(self):
        """将窗口居中显示在屏幕上"""
        # 获取屏幕的几何信息
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()

        # 获取窗口的几何信息
        window_geometry = self.frameGeometry()

        # 计算居中的位置
        x = (screen_geometry.width() - window_geometry.width()) // 2
        y = (screen_geometry.height() - window_geometry.height()) // 2

        # 移动窗口到屏幕中心
        self.move(x, y)

    def init_ui(self):
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)  # 移除边距
        main_layout.setSpacing(0)  # 移除间距

        # 创建导航栏
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(0)
        nav_layout.setContentsMargins(0, 0, 0, 0)

        # 导航按钮
        self.btn_search = QPushButton("查询")
        self.btn_list = QPushButton("列表")
        self.btn_study = QPushButton("学习")
        self.btn_add = QPushButton("添加")
        self.btn_settings = QPushButton("设置")
        self.btn_help = QPushButton("帮助")

        # 设置导航按钮样式
        nav_buttons = [self.btn_search, self.btn_list, self.btn_study,
                       self.btn_add, self.btn_settings, self.btn_help]
        for btn in nav_buttons:
            btn.setCheckable(True)
            btn.setMinimumHeight(35)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #F0F8FF;
                    border: none;
                    padding: 5px 15px;
                    text-align: center;
                    border-right: 1px solid #ddd;
                }
                QPushButton:hover {
                    background-color: #E6E6FA;
                }
                QPushButton:checked {
                    background-color: #E6E6FA;
                    color: black;
                }
            """)

        # 添加到导航栏
        for btn in nav_buttons:
            nav_layout.addWidget(btn)
        nav_layout.addStretch()

        # 创建页面堆栈
        self.stacked_widget = QStackedWidget()

        # 创建各个页面
        self.search_page = SearchPage(self.word_manager, self.tts_manager, self.app_settings)
        self.list_page = ListPage(self.word_manager, self.tts_manager, self.app_settings)
        self.study_page = StudyPage(self.word_manager, self.tts_manager, self.app_settings)
        self.add_page = AddWordPage(self.word_manager, self.app_settings)
        self.settings_page = SettingsPage(self.tts_manager, self.app_settings, self)
        self.help_page = HelpPage(self.app_settings)

        # 添加页面到堆栈
        self.stacked_widget.addWidget(self.search_page)
        self.stacked_widget.addWidget(self.list_page)
        self.stacked_widget.addWidget(self.study_page)
        self.stacked_widget.addWidget(self.add_page)
        self.stacked_widget.addWidget(self.settings_page)
        self.stacked_widget.addWidget(self.help_page)

        # 添加到主布局
        main_layout.addLayout(nav_layout)
        main_layout.addWidget(self.stacked_widget)

        central_widget.setLayout(main_layout)

        # 连接导航按钮事件
        self.btn_search.clicked.connect(lambda: self.switch_page(0))
        self.btn_list.clicked.connect(lambda: self.switch_page(1))
        self.btn_study.clicked.connect(lambda: self.switch_page(2))
        self.btn_add.clicked.connect(lambda: self.switch_page(3))
        self.btn_settings.clicked.connect(lambda: self.switch_page(4))
        self.btn_help.clicked.connect(lambda: self.switch_page(5))

        # 默认选中第一个页面
        self.btn_search.setChecked(True)
        self.stacked_widget.setCurrentIndex(0)

        # 应用初始主题
        self.app_settings.apply_theme()

    def switch_page(self, index):
        """切换页面"""
        # 更新按钮状态
        self.btn_search.setChecked(index == 0)
        self.btn_list.setChecked(index == 1)
        self.btn_study.setChecked(index == 2)
        self.btn_add.setChecked(index == 3)
        self.btn_settings.setChecked(index == 4)
        self.btn_help.setChecked(index == 5)

        # 切换页面
        self.stacked_widget.setCurrentIndex(index)

        # 如果是学习页面，重新加载单词（可能已经添加了新单词）
        if index == 2:  # 学习页面
            self.study_page.words = self.word_manager.get_all_words()
            if self.study_page.words:
                self.study_page.show_word(0)
            else:
                self.study_page.word_label.setText("单词库为空")
                self.study_page.meaning_label.hide()

        # 如果是列表页面，刷新列表
        elif index == 1:  # 列表页面
            self.list_page.refresh_list()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 设置应用程序样式
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())