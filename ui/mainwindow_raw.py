# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gtp_main.ui'
##
## Created by: Qt User Interface Compiler version 5.15.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(996, 750)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.verticalLayout_2 = QVBoxLayout(self.centralwidget)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.frame_head = QFrame(self.centralwidget)
        self.frame_head.setObjectName(u"frame_head")
        self.frame_head.setFrameShape(QFrame.StyledPanel)
        self.frame_head.setFrameShadow(QFrame.Raised)
        self.horizontalLayout = QHBoxLayout(self.frame_head)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, -1, -1, -1)
        self.btn_settings = QPushButton(self.frame_head)
        self.btn_settings.setObjectName(u"btn_settings")
        self.btn_settings.setMinimumSize(QSize(0, 50))
        self.btn_settings.setMaximumSize(QSize(300, 60))

        self.horizontalLayout.addWidget(self.btn_settings)

        self.btn_test = QPushButton(self.frame_head)
        self.btn_test.setObjectName(u"btn_test")
        self.btn_test.setMinimumSize(QSize(0, 50))
        self.btn_test.setMaximumSize(QSize(300, 60))

        self.horizontalLayout.addWidget(self.btn_test)

        self.btn_debug = QPushButton(self.frame_head)
        self.btn_debug.setObjectName(u"btn_debug")
        self.btn_debug.setMinimumSize(QSize(0, 50))
        self.btn_debug.setMaximumSize(QSize(300, 60))

        self.horizontalLayout.addWidget(self.btn_debug)

        self.frame_2 = QFrame(self.frame_head)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Raised)

        self.horizontalLayout.addWidget(self.frame_2)


        self.verticalLayout_2.addWidget(self.frame_head)

        self.frame_main = QFrame(self.centralwidget)
        self.frame_main.setObjectName(u"frame_main")
        self.frame_main.setFrameShape(QFrame.StyledPanel)
        self.frame_main.setFrameShadow(QFrame.Raised)
        self.gridLayout = QGridLayout(self.frame_main)
        self.gridLayout.setSpacing(0)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.widget_test = QWidget(self.frame_main)
        self.widget_test.setObjectName(u"widget_test")
        self.verticalLayout = QVBoxLayout(self.widget_test)
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.function_tree = QTreeView(self.widget_test)
        self.function_tree.setObjectName(u"function_tree")

        self.verticalLayout.addWidget(self.function_tree)


        self.gridLayout.addWidget(self.widget_test, 0, 0, 1, 1)


        self.verticalLayout_2.addWidget(self.frame_main)

        self.frame_log = QFrame(self.centralwidget)
        self.frame_log.setObjectName(u"frame_log")
        self.frame_log.setMaximumSize(QSize(16777215, 200))
        self.frame_log.setFrameShape(QFrame.StyledPanel)
        self.frame_log.setFrameShadow(QFrame.Raised)
        self.gridLayout_2 = QGridLayout(self.frame_log)
        self.gridLayout_2.setSpacing(0)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.gridLayout_2.setContentsMargins(0, 0, 0, 0)
        self.text_browser = QTextBrowser(self.frame_log)
        self.text_browser.setObjectName(u"text_browser")

        self.gridLayout_2.addWidget(self.text_browser, 0, 0, 1, 1)


        self.verticalLayout_2.addWidget(self.frame_log)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.btn_settings.setText(QCoreApplication.translate("MainWindow", u"\u8bbe\u7f6e", None))
        self.btn_test.setText(QCoreApplication.translate("MainWindow", u"\u6d4b\u8bd5", None))
        self.btn_debug.setText(QCoreApplication.translate("MainWindow", u"\u8c03\u8bd5", None))
    # retranslateUi

