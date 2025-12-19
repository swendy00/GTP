from PySide2.QtCore import Qt, QModelIndex
from PySide2.QtGui import QBrush, QColor
from PySide2.QtWidgets import QStyledItemDelegate, QStyleOptionViewItem


class ColorDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
    
    def initStyleOption(self, option: QStyleOptionViewItem, index: QModelIndex):
        super().initStyleOption(option, index)
        # 获取单元格数据
        data = index.data(Qt.DisplayRole)
        row = index.row()
        column = index.column()

        if column == 3:
            if data == "成功":
                option.backgroundBrush = QBrush(QColor(0, 255, 0))
                option.font.setBold(True)
            elif data == "失败":
                option.backgroundBrush = QBrush(QColor(255, 0, 0))
                option.font.setBold(True)
            else:
                # option.backgroundBrush = QBrush(QColor(220, 250, 255))
                option.font.setBold(True)
        # 奇偶行交替背景
        if row % 2 == 0:
            # 如果已经有背景色，可以稍微混合一下
            if option.backgroundBrush.style() == 0:  # 无刷子
                option.backgroundBrush = QBrush(QColor(220, 250, 255))