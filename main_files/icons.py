from pathlib import Path

from PyQt5.QtGui import QColor, QIcon, QPainter, QPixmap


ICON_DIRECTORY = Path(__file__).resolve().parent.parent / "icons"


def load_icon(name):
    path = ICON_DIRECTORY / name
    if not path.is_file():
        raise FileNotFoundError("Icon asset not found: %s" % path)

    icon = QIcon(str(path))
    if icon.isNull():
        raise ValueError("Could not load icon asset: %s" % path)
    return icon


def app_icon(name, color="#087EA4"):
    path = ICON_DIRECTORY / name
    if not path.is_file():
        raise FileNotFoundError("Icon asset not found: %s" % path)

    source = QPixmap(str(path))
    if source.isNull():
        raise ValueError("Could not load icon asset: %s" % path)

    tinted = QPixmap(source.size())
    tinted.fill(QColor(0, 0, 0, 0))
    painter = QPainter(tinted)
    painter.drawPixmap(0, 0, source)
    painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
    painter.fillRect(tinted.rect(), QColor(color))
    painter.end()
    return QIcon(tinted)
