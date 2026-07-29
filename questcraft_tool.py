# -*- coding: utf-8 -*-
"""
QuestCraft 工具 - Android 14 风格界面
一个美观的游戏辅助工具
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFrame, QGraphicsDropShadowEffect, QSpacerItem,
    QSizePolicy, QFileDialog, QMessageBox, QSystemTrayIcon, QMenu, QAction
)
from PyQt5.QtCore import (
    Qt, QPoint, QSize, QPropertyAnimation, QEasingCurve,
    QRect, pyqtSignal, QTimer
)
from PyQt5.QtGui import (
    QColor, QFont, QPainter, QPainterPath, QBrush, QPen,
    QLinearGradient, QIcon, QCursor, QPixmap, QRadialGradient
)


# ==================== 颜色主题 ====================
class Android14Theme:
    """Android 14 Material You 风格配色"""
    # 主色调 - 紫罗兰/靛蓝色调
    PRIMARY = QColor(103, 80, 164)          # 主紫色
    PRIMARY_CONTAINER = QColor(234, 221, 255)
    ON_PRIMARY = QColor(255, 255, 255)
    ON_PRIMARY_CONTAINER = QColor(33, 0, 93)
    
    # 次色调
    SECONDARY = QColor(98, 91, 113)
    SECONDARY_CONTAINER = QColor(232, 222, 248)
    ON_SECONDARY = QColor(255, 255, 255)
    
    # 表面色
    SURFACE = QColor(254, 247, 255)          # 主背景
    SURFACE_VARIANT = QColor(231, 224, 239)
    ON_SURFACE = QColor(29, 27, 32)
    ON_SURFACE_VARIANT = QColor(73, 69, 79)
    
    # 容器色
    SURFACE_CONTAINER = QColor(247, 242, 250)
    SURFACE_CONTAINER_HIGH = QColor(241, 236, 244)
    
    # 错误色
    ERROR = QColor(186, 26, 26)
    
    # 按钮颜色
    BUTTON_BG = QColor(103, 80, 164)
    BUTTON_HOVER = QColor(125, 103, 187)
    BUTTON_PRESSED = QColor(82, 60, 143)
    
    # 关闭按钮
    CLOSE_RED = QColor(219, 48, 105)
    
    # 渐变背景
    GRADIENT_START = QColor(255, 255, 255)
    GRADIENT_END = QColor(240, 230, 255)


# ==================== 圆形按钮组件 ====================
class CircleButton(QPushButton):
    """圆形按钮 - 用于窗口控制"""
    
    def __init__(self, parent=None, radius=20):
        super().__init__(parent)
        self.radius = radius
        self.setFixedSize(radius * 2, radius * 2)
        self.setCursor(Qt.PointingHandCursor)
        self._bg_color = QColor(231, 224, 239)
        self._hover_color = QColor(208, 188, 255)
        self._pressed_color = QColor(188, 165, 235)
        self._icon_color = QColor(73, 69, 79)
        self._is_pressed = False
        
    def setColors(self, bg, hover, pressed, icon):
        self._bg_color = bg
        self._hover_color = hover
        self._pressed_color = pressed
        self._icon_color = icon
        
    def enterEvent(self, event):
        self._is_pressed = False
        self.update()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self._is_pressed = False
        self.update()
        super().leaveEvent(event)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._is_pressed = True
            self.update()
        super().mousePressEvent(event)
        
    def mouseReleaseEvent(self, event):
        self._is_pressed = False
        self.update()
        super().mouseReleaseEvent(event)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制圆形背景
        path = QPainterPath()
        path.addEllipse(self.rect())
        
        if self._is_pressed:
            painter.fillPath(path, self._pressed_color)
        elif self.underMouse():
            painter.fillPath(path, self._hover_color)
        else:
            painter.fillPath(path, self._bg_color)
        
        # 绘制图标
        painter.setPen(QPen(self._icon_color, 2))
        painter.setBrush(Qt.NoBrush)
        
        cx = self.width() / 2
        cy = self.height() / 2
        
        if self.objectName() == "minimize":
            # 最小化图标 - 横线
            painter.drawLine(int(cx - 6), int(cy), int(cx + 6), int(cy))
        elif self.objectName() == "close":
            # 关闭图标 - X
            pen = QPen(self._icon_color, 2.5, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.drawLine(int(cx - 5), int(cy - 5), int(cx + 5), int(cy + 5))
            painter.drawLine(int(cx + 5), int(cy - 5), int(cx - 5), int(cy + 5))
        
        painter.end()


# ==================== 功能按钮组件 ====================
class FeatureButton(QPushButton):
    """功能选项按钮 - Android 14 风格"""
    
    def __init__(self, text, icon_text, parent=None):
        super().__init__(parent)
        self._text = text
        self._icon_text = icon_text
        self._hover = False
        self._pressed = False
        
        self.setFixedHeight(72)
        self.setCursor(Qt.PointingHandCursor)
        self.setObjectName("featureButton")
        
    def enterEvent(self, event):
        self._hover = True
        self.update()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self._hover = False
        self._pressed = False
        self.update()
        super().leaveEvent(event)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._pressed = True
            self.update()
        super().mousePressEvent(event)
        
    def mouseReleaseEvent(self, event):
        self._pressed = False
        self.update()
        super().mouseReleaseEvent(event)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制圆角背景
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 20, 20)
        
        if self._pressed:
            painter.fillPath(path, QColor(208, 188, 255))
        elif self._hover:
            painter.fillPath(path, QColor(234, 221, 255))
        else:
            painter.fillPath(path, QColor(247, 242, 250))
        
        # 绘制左侧装饰条
        deco_path = QPainterPath()
        deco_path.addRoundedRect(8, 20, 5, self.height() - 40, 2, 2)
        painter.fillPath(deco_path, QColor(103, 80, 164))
        
        # 绘制图标圆圈
        icon_cx = 38
        icon_cy = self.height() / 2
        icon_r = 18
        
        # 图标背景圆
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(103, 80, 164))
        painter.drawEllipse(int(icon_cx - icon_r), int(icon_cy - icon_r), 
                          int(icon_r * 2), int(icon_r * 2))
        
        # 图标文字
        painter.setPen(QPen(QColor(255, 255, 255)))
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        painter.setFont(font)
        
        text_rect = QRect(int(icon_cx - icon_r), int(icon_cy - icon_r), 
                         int(icon_r * 2), int(icon_r * 2))
        painter.drawText(text_rect, Qt.AlignCenter, self._icon_text)
        
        # 绘制主文本
        painter.setPen(QPen(QColor(29, 27, 32)))
        font = QFont()
        font.setPointSize(11)
        font.setBold(False)
        painter.setFont(font)
        painter.drawText(72, 0, self.width() - 100, self.height(), 
                       Qt.AlignVCenter | Qt.AlignLeft, self._text)
        
        # 绘制右侧箭头
        painter.setPen(QPen(QColor(73, 69, 79), 2))
        pen = QPen(QColor(73, 69, 79), 2, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        
        arrow_x = self.width() - 30
        arrow_cy = self.height() / 2
        painter.drawLine(int(arrow_x - 5), int(arrow_cy - 5), int(arrow_x + 5), int(arrow_cy))
        painter.drawLine(int(arrow_x - 5), int(arrow_cy + 5), int(arrow_x + 5), int(arrow_cy))
        
        painter.end()


# ==================== 主窗口 ====================
class QuestCraftWindow(QWidget):
    """QuestCraft 主窗口 - Android 14 风格"""
    
    def __init__(self):
        super().__init__()
        self._drag_pos = None
        self._setup_ui()
        
    def _setup_ui(self):
        # 窗口基础设置
        self.setWindowTitle("QuestCraft 工具")
        self.setFixedSize(440, 600)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 根容器
        self.root_container = QFrame()
        self.root_container.setObjectName("rootContainer")
        root_layout = QVBoxLayout(self.root_container)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        
        # 标题栏
        title_bar = self._create_title_bar()
        root_layout.addWidget(title_bar)
        
        # 内容区域
        content = self._create_content()
        root_layout.addWidget(content, 1)
        
        # 底部版权
        footer = self._create_footer()
        root_layout.addWidget(footer)
        
        main_layout.addWidget(self.root_container)
        
        # 窗口阴影
        self._add_shadow_effect()
        
    def _create_title_bar(self):
        """创建标题栏"""
        bar = QFrame()
        bar.setObjectName("titleBar")
        bar.setFixedHeight(72)
        bar.setCursor(Qt.SizeAll)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 10, 0)
        layout.setSpacing(10)
        
        # Logo / 图标区域
        logo_container = QFrame()
        logo_container.setFixedSize(40, 40)
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        
        logo_label = QLabel("Q")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #6750a4, stop:1 #9a82d8);
                color: white;
                border-radius: 20px;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        logo_label.setFixedSize(40, 40)
        logo_layout.addWidget(logo_label)
        layout.addWidget(logo_container)
        
        # 标题文字
        title_label = QLabel("QuestCraft 工具")
        title_label.setObjectName("titleLabel")
        title_label.setStyleSheet("""
            QLabel {
                color: #1d1b20;
                font-size: 16px;
                font-weight: 600;
                font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            }
        """)
        layout.addWidget(title_label, 1)
        
        # 窗口控制按钮
        btn_container = QHBoxLayout()
        btn_container.setSpacing(8)
        
        # 最小化按钮
        self.minimize_btn = CircleButton()
        self.minimize_btn.setObjectName("minimize")
        self.minimize_btn.setColors(
            QColor(231, 224, 239), QColor(208, 188, 255),
            QColor(188, 165, 235), QColor(73, 69, 79)
        )
        self.minimize_btn.clicked.connect(self.showMinimized)
        btn_container.addWidget(self.minimize_btn)
        
        # 关闭按钮
        self.close_btn = CircleButton()
        self.close_btn.setObjectName("close")
        self.close_btn.setColors(
            QColor(231, 224, 239), QColor(255, 205, 210),
            QColor(239, 183, 198), QColor(186, 26, 26)
        )
        self.close_btn.clicked.connect(self.close)
        btn_container.addWidget(self.close_btn)
        
        layout.addLayout(btn_container)
        
        return bar
        
    def _create_content(self):
        """创建内容区域"""
        content = QFrame()
        content.setObjectName("content")
        content.setStyleSheet("QFrame#content { background: transparent; }")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(16)
        
        # 欢迎语
        welcome = QLabel("欢迎使用")
        welcome.setStyleSheet("""
            QLabel {
                color: #6750a4;
                font-size: 13px;
                font-weight: 500;
                padding: 0 4px;
            }
        """)
        layout.addWidget(welcome)
        
        # 副标题
        subtitle = QLabel("请选择要执行的操作")
        subtitle.setStyleSheet("""
            QLabel {
                color: #49454f;
                font-size: 12px;
                padding: 0 4px;
                margin-bottom: 4px;
            }
        """)
        layout.addWidget(subtitle)
        
        # 选项区域
        options_container = QFrame()
        options_layout = QVBoxLayout(options_container)
        options_layout.setContentsMargins(0, 0, 0, 0)
        options_layout.setSpacing(12)
        
        # 选项 1: 补全游戏资源
        self.btn_resources = FeatureButton("补全游戏资源", "游")
        self.btn_resources.clicked.connect(self._on_complete_resources)
        options_layout.addWidget(self.btn_resources)
        
        # 选项 2: 手动安装 JRE
        self.btn_jre = FeatureButton("手动安装 JRE (Java 环境)", "J")
        self.btn_jre.clicked.connect(self._on_install_jre)
        options_layout.addWidget(self.btn_jre)
        
        # 选项 3: 补全模组资源
        self.btn_mods = FeatureButton("补全模组资源", "模")
        self.btn_mods.clicked.connect(self._on_complete_mods)
        options_layout.addWidget(self.btn_mods)
        
        layout.addWidget(options_container)
        
        # 弹性空间
        layout.addStretch()
        
        # 状态提示框
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            QFrame {
                background: #eaddff;
                border-radius: 16px;
                padding: 12px;
            }
        """)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(16, 12, 16, 12)
        
        status_icon = QLabel("💡")
        status_icon.setStyleSheet("font-size: 16px;")
        status_layout.addWidget(status_icon)
        
        status_text = QLabel("选择上方选项以开始，工具会自动检测环境")
        status_text.setStyleSheet("""
            QLabel {
                color: #21005d;
                font-size: 12px;
                line-height: 1.4;
            }
        """)
        status_text.setWordWrap(True)
        status_layout.addWidget(status_text, 1)
        
        layout.addWidget(status_frame)
        
        return content
        
    def _create_footer(self):
        """创建底部版权"""
        footer = QFrame()
        footer.setObjectName("footer")
        footer.setFixedHeight(50)
        
        layout = QVBoxLayout(footer)
        layout.setContentsMargins(20, 0, 20, 0)
        
        copyright_label = QLabel("QuestCraft Tool v1.0.0")
        copyright_label.setAlignment(Qt.AlignCenter)
        copyright_label.setStyleSheet("""
            QLabel {
                color: #736f79;
                font-size: 11px;
                font-family: 'Segoe UI', sans-serif;
            }
        """)
        layout.addWidget(copyright_label)
        
        return footer
        
    def _add_shadow_effect(self):
        """添加阴影效果"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 8)
        self.root_container.setGraphicsEffect(shadow)
        
    def paintEvent(self, event):
        """绘制窗口圆角和背景"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制圆角背景
        path = QPainterPath()
        rect = self.rect()
        path.addRoundedRect(rect, 28, 28)
        
        # 渐变背景
        gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
        gradient.setColorAt(0, QColor(254, 247, 255))
        gradient.setColorAt(0.5, QColor(247, 242, 250))
        gradient.setColorAt(1, QColor(240, 230, 255))
        
        painter.fillPath(path, gradient)
        
        # 绘制边框
        pen = QPen(QColor(208, 188, 255, 120), 1)
        painter.setPen(pen)
        painter.drawPath(path)
        
        painter.end()
        
    # ==================== 拖拽窗口 ====================
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
            
    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()
            
    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        
    # ==================== 功能回调 ====================
    def _on_complete_resources(self):
        """补全游戏资源"""
        directory = QFileDialog.getExistingDirectory(self, "选择游戏目录")
        if directory:
            QMessageBox.information(
                self, "提示",
                f"已选择目录：\n{directory}\n\n正在补全游戏资源..."
            )
            
    def _on_install_jre(self):
        """手动安装 JRE"""
        QMessageBox.information(
            self, "JRE 安装",
            "JRE (Java Runtime Environment) 安装向导\n\n"
            "将打开安装程序..."
        )
        
    def _on_complete_mods(self):
        """补全模组资源"""
        directory = QFileDialog.getExistingDirectory(self, "选择模组目录")
        if directory:
            QMessageBox.information(
                self, "提示",
                f"已选择目录：\n{directory}\n\n正在补全模组资源..."
            )


# ==================== 启动应用 ====================
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # 设置全局字体
    font = QFont()
    font.setFamily("Microsoft YaHei, Segoe UI, sans-serif")
    app.setFont(font)
    
    window = QuestCraftWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
