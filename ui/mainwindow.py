import sys
import pyperclip
import PySide2
from PySide2.QtCore import Qt, QPoint
from PySide2.QtGui import QStandardItemModel, QStandardItem
from PySide2.QtWidgets import QMainWindow, QApplication, QFrame, QWidget, QMenu, QAction

from ui.mainwindow_raw import Ui_MainWindow
from ui.widgets_hub import ColorDelegate
from util.xml_handler import get_xml_str, xml_parser


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        # 1.1 Model（数据层）
        self.model = QStandardItemModel()
        # 设置列标题（树可以有多列，这里仅1列）
        self.model.setHorizontalHeaderLabels(["选择", "测试项", "Payload", "描述", "测试结果", "测试信息"])
        # 使用模型
        self.function_tree.setModel(self.model)
        self.function_tree.setExpandsOnDoubleClick(True)
        self.function_tree.doubleClicked.connect(self.function_tree_double_clicked)
        # self.function_tree.header().sectionResized.connect(self.resize_tree_header)
        # 绑定右键菜单信号
        self.function_tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.function_tree.customContextMenuRequested.connect(self.show_context_menu)

        # 委托颜色
        delegate = ColorDelegate(self.function_tree)
        self.function_tree.setItemDelegate(delegate)

        # 更新测试项目内容
        self.update_test_items()
        self.resize_function_tree()
        # 树状图(测试项信息)的右键菜单
        self.menu = QMenu(self.function_tree)
        self.init_function_tree_menu()
        self.setWindowTitle("GTP测试助手")

    def init_function_tree_menu(self):
        # 添加一级菜单项
        action1 = QAction("执行当前", self)
        action1.triggered.connect(lambda: print("点击了 执行当前行"))
        self.menu.addAction(action1)
        action1_1 = QAction("执行已勾选", self)
        action1_1.triggered.connect(lambda: print("点击了 执行勾选内容"))
        self.menu.addAction(action1_1)
        action2 = QAction("停止", self)
        action2.triggered.connect(lambda: print("点击了 停止测试"))
        self.menu.addAction(action2)
        # 添加分隔线
        self.menu.addSeparator()
        action3 = QAction("复制GTP报文 (Req)", self)
        action3.triggered.connect(self.event_copy_gtp)
        self.menu.addAction(action3)
        action4 = QAction("复制GTP报文 (Rsp)", self)
        action4.triggered.connect(self.event_copy_gtp)
        self.menu.addAction(action4)
        # 添加分隔线
        self.menu.addSeparator()

        # 创建子菜单（核心：子菜单也是QMenu，用addMenu添加）
        sub_menu = QMenu("更多操作", self)
        # 子菜单添加菜单项
        sub_action1 = QAction("导出为TXT", self)
        sub_action1.triggered.connect(lambda: print("导出TXT"))
        sub_menu.addAction(sub_action1)

        sub_action2 = QAction("导出为Excel", self)
        sub_action2.triggered.connect(lambda: print("导出Excel"))
        sub_menu.addAction(sub_action2)

        # 子菜单再嵌套子菜单（多级）
        sub_sub_menu = QMenu("导出设置", self)
        sub_sub_menu.addAction("保留格式")
        sub_sub_menu.addAction("仅导出内容")
        sub_menu.addMenu(sub_sub_menu)  # 嵌套到上一级子菜单

        # 将子菜单添加到主右键菜单
        self.menu.addMenu(sub_menu)

    def function_tree_double_clicked(self, index):
        if not index.isValid() or index.column() == 2:
            return
        # 通过model获取index
        row_root_index = self.model.index(index.row(), 0, index.parent())
        item = self.model.itemFromIndex(row_root_index)
        if not item:
            return
        # 如果有子项, 执行展开/收起
        if item.hasChildren():
            if self.function_tree.isExpanded(row_root_index):
                self.function_tree.collapse(row_root_index)
            else:
                self.function_tree.expand(row_root_index)

    def event_copy_gtp(self):
        pyperclip.copy("D0D2C5C2001E0003040000A723230600A13A0000000002000100E8034040317CC305")

    def show_context_menu(self, pos: QPoint):
        print("展示右键菜单")
        # 第二步：获取点击索引
        index = self.function_tree.indexAt(pos)
        if not index.isValid():
            return

        # 2. 获取点击的节点和层级信息
        # 获取当前行的根索引（无论点击哪一列，都取第0列的行索引）
        row_root_index = self.model.index(index.row(), 0, index.parent())
        item = self.model.itemFromIndex(row_root_index)
        # print("text: ", item.text(), f"row: {item.row()}")
        # print(f'item.hasChildren: {item.hasChildren()}')
        # print("------" * 10)
        # item1 = self.model.itemFromIndex(index)
        # print("text: ", item1.text(), f"row: {item1.row()}")
        # print(f'item.hasChildren: {item1.hasChildren()}')
        print("======" * 10)
        for action in self.menu.actions():
            if action.isSeparator():
                continue
            sub_menu = action.menu()
            if sub_menu:
                pass
                # print(f"有子菜单 - {action.text()}")
            else:
                # print(f"菜单项 - {action.text()}")
                if "复制GTP报文" in action.text():
                    action.setDisabled(item.hasChildren())

        self.menu.exec_(self.function_tree.mapToGlobal(pos))




    def showEvent(self, event: PySide2.QtGui.QShowEvent) -> None:
        """
        重写显示事件, 显示窗口时触发
        :param event: 事件
        :return:
        """
        event.accept()
        # 触发一次设置树形控件列宽
        self.resize_function_tree()

    def resizeEvent(self, event: PySide2.QtGui.QResizeEvent) -> None:
        """
        重写修改窗口大小事件, 窗口大小改变时会触发
        :param event: 事件
        :return:
        """
        event.accept()
        self.resize_function_tree()

    def resize_function_tree(self):
        """重新设置树形控件的列宽, 改善视觉效果"""
        # ["选择", "测试项", "Payload", "描述", "测试结果", "测试信息"]
        # 获取垂直滚动条宽度, 在修改各列宽度占比时更精准
        v_scrollbar_width = self.function_tree.verticalScrollBar().width()
        h_scrollbar_width = self.function_tree.horizontalScrollBar().width()
        if v_scrollbar_width == h_scrollbar_width or v_scrollbar_width > 30:
            v_scrollbar_width = 15
        else:
            v_scrollbar_width += 5
        # 整个function_tree控件的宽度
        header_length = self.function_tree.width()
        # 选择、测试结果的 宽度
        result_length = 80
        self.function_tree.setColumnWidth(0, result_length)
        self.function_tree.setColumnWidth(4, result_length)
        # 除了第0列、第3列和垂直滚动条宽度，用于后续分配
        left_length = header_length - result_length * 2 - v_scrollbar_width
        # 剩余的列宽度, 测试项(第1列)占比50%, 失败项信息(第4列)占比25%, 剩余的就是描述列(第2列)
        item_length = 500 if int(left_length * 0.4) > 500 else int(left_length * 0.4)
        test_msg_length = 300 if int(left_length * 0.2) > 300 else int(left_length * 0.2)
        payload_length = 300 if int(left_length * 0.15) > 300 else int(left_length * 0.15)
        desc_length = left_length - item_length - test_msg_length - payload_length
        self.function_tree.setColumnWidth(1, item_length)
        self.function_tree.setColumnWidth(2, payload_length)
        self.function_tree.setColumnWidth(3, desc_length)
        self.function_tree.setColumnWidth(5, test_msg_length)

    def new_item(self, item_data, father_item=None):
        if not isinstance(item_data, dict):
            print(f"new_item error: 数据类型异常: {item_data}")
            return

        if not father_item:
            father_item = self.model.invisibleRootItem()
        # print(f"item_data: {item_data}")
        item_check = QStandardItem()
        item_check.setCheckState(Qt.Unchecked)
        item_check.setCheckable(True)
        item_title = QStandardItem(item_data["attrib"]["Title"])
        item_result = QStandardItem("")
        item_payload = QStandardItem(f"")
        item_desc = QStandardItem(item_data["attrib"]["Desc"])
        item_test_msg = QStandardItem(f"")
        # 组装行
        group_row = [item_check, item_title, item_payload, item_desc, item_result, item_test_msg]
        for item in group_row:
            if group_row[2] == item:
                continue
            item.setEditable(False)
        # 添加到父节点
        father_item.appendRow(group_row)
        if 'ItemList' in item_data:
            parent = father_item.child(father_item.rowCount() - 1)
            for new_item_data in item_data["ItemList"]:
                self.new_item(new_item_data, parent)

    def update_test_items(self):
        xml_path = r"D:\tmp\config.xml"
        ret, xml_data = get_xml_str(xml_path)
        if not ret:
            print(f"error:{xml_data}")
            return
        ret = xml_parser(xml_data)
        # 获取模型的根节点（正确方式）
        # root_item = self.model.invisibleRootItem()

        for item_data in ret:
            self.new_item(item_data)


        # for i in range(200):
        #     # 一级节点：测试组1
        #     group1_check = QStandardItem()
        #     group1_check.setCheckState(Qt.Unchecked)
        #     group1_check.setCheckable(True)
        #     group1 = QStandardItem(f"测试组{i+1}")
        #     group1_result = QStandardItem("")
        #     group1_payload = QStandardItem(f"")
        #     group1_desc = QStandardItem(f"{i + 1}")
        #     group1_test_msg = QStandardItem(f"")
        #     # 组装测试组1的行
        #     group1_row = [group1_check, group1, group1_payload, group1_desc, group1_result, group1_test_msg]
        #     for item in group1_row:
        #         if group1_row[2] == item:
        #             continue
        #         item.setEditable(False)
        #     # 添加到根节点
        #     root_item.appendRow(group1_row)
        #     # 获取刚添加的测试组1节点（直接通过rowCount获取最后一行）
        #     group1_parent = root_item.child(root_item.rowCount() - 1)
        #
        #     # 为测试组1添加子节点：登录测试
        #     login_test_check = QStandardItem()
        #     login_test_check.setCheckState(Qt.Unchecked)
        #     login_test_check.setCheckable(True)
        #     login_test = QStandardItem("登录测试")
        #     login_result = QStandardItem("")
        #     login_payload = QStandardItem(f"")
        #     login_desc = QStandardItem("用户名密码正确，登录流程正常")
        #     login_test_msg = QStandardItem("")
        #     login_item = [login_test_check, login_test, login_payload, login_desc, login_result, login_test_msg]
        #     for item in login_item:
        #         if login_item[2] == item:
        #             continue
        #         item.setEditable(False)
        #     group1_parent.appendRow(login_item)
        #
        #     # 为测试组1添加子节点：登出测试
        #     logout_test_check = QStandardItem()
        #     logout_test_check.setCheckState(Qt.Unchecked)
        #     logout_test_check.setCheckable(True)
        #     logout_test = QStandardItem("登出测试")
        #     logout_result = QStandardItem("")
        #     logout_payload = QStandardItem("")
        #     logout_desc = QStandardItem("登出后未正确清除会话信息")
        #     logout_test_msg = QStandardItem("")
        #     logout_item = [logout_test_check, logout_test, logout_payload, logout_desc, logout_result, logout_test_msg]
        #     for item in logout_item:
        #         if logout_item[2] == item:
        #             continue
        #         item.setEditable(False)
        #     group1_parent.appendRow(logout_item)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    mainwindow = MainWindow()
    mainwindow.show()

    sys.exit(app.exec_())