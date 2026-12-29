DARK_STYLESHEET = """
* { font-family: "Segoe UI"; }
QWidget { background: #0D1420; color: #F1F5F9; font-size: 13px; }
QMainWindow { background: #0D1420; }
QFrame#sidebar { background: #111C2B; border-right: 1px solid #28384C; }
QFrame#card { background: #172437; border: 1px solid #28384C; border-radius: 8px; }
QFrame#subcard { background: #1D2C40; border: 1px solid #28384C; border-radius: 7px; }
QFrame#topbar { background: #111C2B; border-bottom: 1px solid #28384C; }
QLabel#muted { color: #94A3B8; }
QLabel#eyebrow { color: #94A3B8; font-size: 11px; font-weight: 600; }
QLabel#pageTitle { font-size: 22px; font-weight: 650; color: #F1F5F9; }
QLabel#cardTitle { font-size: 15px; font-weight: 600; color: #F1F5F9; }
QLabel#statValue { font-size: 27px; font-weight: 650; color: #F1F5F9; }
QLabel#brand { font-size: 16px; font-weight: 750; letter-spacing: 1px; }
QLabel#brandMark { color: #36C5F0; font-size: 20px; font-weight: 800; }
QPushButton {
    min-height: 34px; padding: 0 13px; color: #F1F5F9;
    background: #1D2C40; border: 1px solid #28384C; border-radius: 6px;
    font-weight: 600;
}
QPushButton:hover { background: #263951; border-color: #3A5069; }
QPushButton:pressed { background: #142236; }
QPushButton[variant="primary"] { color: #0D1420; background: #36C5F0; border-color: #36C5F0; }
QPushButton[variant="primary"]:hover { background: #62D2F4; border-color: #62D2F4; }
QPushButton[variant="danger"] { color: #FCA5A5; background: #301F2B; border-color: #593343; }
QPushButton[variant="link"] { color: #36C5F0; background: transparent; border: none; padding: 0 5px; }
QPushButton[variant="nav"] {
    min-height: 40px; text-align: left; padding: 0 13px; background: transparent;
    border: 0; border-left: 3px solid transparent; border-radius: 5px;
    color: #94A3B8; font-weight: 500;
}
QPushButton[variant="nav"]:hover { background: #18283B; color: #F1F5F9; }
QPushButton[variant="nav"][active="true"] { color: #F1F5F9; background: #17354B; border-left-color: #36C5F0; }
QPushButton[variant="tab"] {
    min-height: 38px; padding: 0 12px; color: #94A3B8; background: transparent;
    border: 0; border-bottom: 2px solid transparent; border-radius: 0;
}
QPushButton[variant="tab"]:hover { color: #F1F5F9; }
QPushButton[variant="tab"][active="true"] { color: #36C5F0; border-bottom-color: #36C5F0; }
QLineEdit, QComboBox, QSpinBox, QDateEdit {
    min-height: 35px; padding: 0 10px; color: #F1F5F9;
    background: #0D1420; border: 1px solid #28384C; border-radius: 6px;
    selection-background-color: #24526A;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus { border-color: #36C5F0; }
QComboBox::drop-down, QDateEdit::drop-down { border: 0; width: 25px; }
QComboBox QAbstractItemView {
    background: #172437; color: #F1F5F9; selection-background-color: #1D4660;
    border: 1px solid #28384C;
}
QSpinBox::up-button, QSpinBox::down-button { width: 17px; background: #1D2C40; border: 0; }
QTableWidget {
    background: #172437; alternate-background-color: #19283B;
    color: #F1F5F9; border: 0; gridline-color: #28384C;
    selection-background-color: #193A52; selection-color: #F1F5F9;
}
QTableWidget::item { padding: 7px 9px; border-bottom: 1px solid #28384C; }
QHeaderView::section {
    background: #172437; color: #94A3B8; border: 0;
    border-bottom: 1px solid #28384C; padding: 9px; font-weight: 600;
}
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: #111C2B; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: #34465C; min-height: 28px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QDialog { background: #111C2B; }
QDialogButtonBox { button-layout: 0; }
QToolTip { background: #1D2C40; color: #F1F5F9; border: 1px solid #3A5069; padding: 5px; }
"""


LIGHT_STYLESHEET = """
* { font-family: "Segoe UI"; }
QWidget { background: #F4F7FB; color: #162235; font-size: 13px; }
QMainWindow { background: #F4F7FB; }
QFrame#sidebar { background: #FFFFFF; border-right: 1px solid #D9E2EC; }
QFrame#card { background: #FFFFFF; border: 1px solid #D9E2EC; border-radius: 8px; }
QFrame#subcard { background: #F1F5F9; border: 1px solid #D9E2EC; border-radius: 7px; }
QFrame#topbar { background: #FFFFFF; border-bottom: 1px solid #D9E2EC; }
QLabel#muted, QLabel#eyebrow { color: #64748B; }
QLabel#pageTitle, QLabel#cardTitle, QLabel#statValue, QLabel#brand { color: #162235; }
QLabel#brandMark { color: #087EA4; font-size: 20px; font-weight: 800; }
QPushButton { min-height: 34px; padding: 0 13px; color: #162235; background: #EDF2F7; border: 1px solid #D9E2EC; border-radius: 6px; font-weight: 600; }
QPushButton:hover { background: #E1EAF2; }
QPushButton[variant="primary"] { color: #FFFFFF; background: #087EA4; border-color: #087EA4; }
QPushButton[variant="danger"] { color: #B42332; background: #FFF1F2; border-color: #F5C2C7; }
QPushButton[variant="link"] { color: #087EA4; background: transparent; border: none; }
QPushButton[variant="nav"] { min-height: 40px; text-align: left; padding: 0 13px; background: transparent; border: 0; border-left: 3px solid transparent; border-radius: 5px; color: #64748B; }
QPushButton[variant="nav"][active="true"] { color: #087EA4; background: #E6F5FA; border-left-color: #087EA4; }
QPushButton[variant="tab"] { min-height: 38px; padding: 0 12px; color: #64748B; background: transparent; border: 0; border-bottom: 2px solid transparent; border-radius: 0; }
QPushButton[variant="tab"][active="true"] { color: #087EA4; border-bottom-color: #087EA4; }
QLineEdit, QComboBox, QSpinBox, QDateEdit { min-height: 35px; padding: 0 10px; color: #162235; background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; }
QTableWidget { background: #FFFFFF; alternate-background-color: #F7F9FC; color: #162235; border: 0; gridline-color: #D9E2EC; selection-background-color: #E6F5FA; }
QTableWidget::item { padding: 7px 9px; border-bottom: 1px solid #E5EAF0; }
QHeaderView::section { background: #FFFFFF; color: #64748B; border: 0; border-bottom: 1px solid #D9E2EC; padding: 9px; font-weight: 600; }
QDialog { background: #FFFFFF; }
"""
