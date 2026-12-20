import sys

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import (
    QColor, QPainter, QPen, QFont
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QSpinBox, QComboBox,
    QFrame, QColorDialog
)

VERSION = "0.1.0"

STYLE = """
QWidget {
    background: #101118;
    color: #EAEAF2;
    font-family: Segoe UI;
    font-size: 14px;
}

QMainWindow {
    background: #0C0D12;
}

QFrame#panel {
    background: #181A24;
    border: 1px solid #292C3B;
    border-radius: 12px;
}

QLabel {
    background: transparent;
    border: none;
}

QLabel#title {
    font-size: 23px;
    font-weight: bold;
    color: #C2A4FF;
}

QLabel#section {
    font-size: 12px;
    font-weight: bold;
    color: #AC8DFF;
}

QLabel#muted {
    color: #9599AC;
    font-size: 12px;
}

QPushButton {
    background: #282B3A;
    border: 1px solid #36394B;
    border-radius: 8px;
    padding: 11px;
}

QPushButton:hover {
    background: #393D54;
}

QPushButton:pressed {
    background: #6341C6;
}

QPushButton#primary {
    background: #8054E8;
    color: white;
    font-weight: bold;
    border: none;
}

QPushButton#primary:hover {
    background: #966BFF;
}

QSpinBox, QComboBox {
    background: #242735;
    border: 1px solid #373B4E;
    border-radius: 7px;
    padding: 8px;
}

QStatusBar {
    background: #181A24;
    color: #A5A9BE;
}
"""


class MosaicCanvas(QWidget):

    def __init__(self):
        super().__init__()

        self.columns = 9
        self.rows = 16

        self.aspect = (9, 16)

        self.selected = set()
        self.colors = {}

        self.on_selection = None

        self.setMinimumSize(300, 380)

    def work_rect(self):

        aw, ah = self.aspect

        w = self.width() - 50
        h = self.height() - 50

        scale = min(w / aw, h / ah)

        width = aw * scale
        height = ah * scale

        return QRectF(
            (self.width() - width) / 2,
            (self.height() - height) / 2,
            width,
            height
        )

    def tile_rect(self, index):

        area = self.work_rect()

        w = area.width() / self.columns
        h = area.height() / self.rows

        x = index % self.columns
        y = index // self.columns

        return QRectF(
            area.left() + x * w,
            area.top() + y * h,
            w,
            h
        )

    def set_grid(self, columns, rows):

        self.columns = columns
        self.rows = rows

        self.selected.clear()

        self.notify()
        self.update()

    def select_all(self):

        self.selected = set(
            range(self.columns * self.rows)
        )

        self.notify()
        self.update()

    def clear_selection(self):

        self.selected.clear()

        self.notify()
        self.update()

    def notify(self):

        if self.on_selection:
            self.on_selection()

    def apply_color(self, color):

        for index in self.selected:
            self.colors[index] = QColor(color)

        self.update()

    def reset_colors(self):

        for index in self.selected:
            self.colors.pop(index, None)

        self.update()

    def mousePressEvent(self, event):

        if event.button() != Qt.MouseButton.LeftButton:
            return

        point = event.position()
        area = self.work_rect()

        if not area.contains(point):
            self.clear_selection()
            return

        x = int(
            (point.x() - area.left())
            / area.width() * self.columns
        )

        y = int(
            (point.y() - area.top())
            / area.height() * self.rows
        )

        x = min(x, self.columns - 1)
        y = min(y, self.rows - 1)

        index = y * self.columns + x

        ctrl = (
            event.modifiers()
            & Qt.KeyboardModifier.ControlModifier
        )

        if ctrl:

            if index in self.selected:
                self.selected.remove(index)
            else:
                self.selected.add(index)

        else:
            self.selected = {index}

        self.notify()
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#0C0D13")
        )

        area = self.work_rect()

        painter.fillRect(
            area,
            QColor("#11131B")
        )

        count = self.columns * self.rows

        for index in range(count):

            rect = self.tile_rect(index)

            inner = rect.adjusted(
                1, 1, -1, -1
            )

            default = (
                "#282C3A"
                if index % 2 == 0
                else "#303445"
            )

            color = self.colors.get(
                index,
                QColor(default)
            )

            painter.fillRect(
                inner,
                color
            )

            middle = rect.center().y()

            painter.setPen(
                QPen(QColor("#10121A"), 1)
            )

            painter.drawLine(
                int(rect.left()),
                int(middle),
                int(rect.right()),
                int(middle)
            )

            if rect.width() > 23 and rect.height() > 20:

                painter.setFont(
                    QFont("Segoe UI", 8)
                )

                painter.setPen(
                    QColor("#B5BACB")
                )

                painter.drawText(
                    rect,
                    Qt.AlignmentFlag.AlignCenter,
                    str(index + 1)
                )

            if index in self.selected:

                painter.setPen(
                    QPen(QColor("#B58AFF"), 3)
                )

                painter.drawRect(inner)

        painter.setPen(
            QPen(QColor("#54596D"), 1)
        )

        painter.drawRect(area)

        painter.end()


class MahoStudio(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "MAHO STUDIO — " + VERSION
        )

        self.resize(1350, 850)

        self.setMinimumSize(900, 600)

        root = QWidget()

        self.setCentralWidget(root)

        main = QVBoxLayout(root)

        main.setContentsMargins(
            15, 15, 15, 15
        )

        main.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("◈  MAHO STUDIO")
        title.setObjectName("title")

        header.addWidget(title)

        header.addStretch()

        version = QLabel(
            "MOSAIC EDITOR  /  " + VERSION
        )

        version.setObjectName("muted")

        header.addWidget(version)

        main.addLayout(header)

        workspace = QHBoxLayout()
        workspace.setSpacing(12)

        left = self.panel(220)

        left_layout = QVBoxLayout(left)

        left_layout.setSpacing(12)

        left_layout.addWidget(
            self.section("РАБОЧЕЕ ПРОСТРАНСТВО")
        )

        left_layout.addWidget(
            QLabel("Формат проекта")
        )

        self.format_box = QComboBox()

        self.format_box.addItems([
            "9:16 — Вертикальный",
            "16:9 — Горизонтальный",
            "1:1 — Квадрат",
            "4:5 — Публикация"
        ])

        left_layout.addWidget(
            self.format_box
        )

        left_layout.addWidget(
            self.section("НАСТРОЙКА СЕТКИ")
        )

        left_layout.addWidget(
            QLabel("Столбцы")
        )

        self.columns = QSpinBox()

        self.columns.setRange(1, 60)
        self.columns.setValue(9)

        left_layout.addWidget(
            self.columns
        )

        left_layout.addWidget(
            QLabel("Строки")
        )

        self.rows = QSpinBox()

        self.rows.setRange(1, 80)
        self.rows.setValue(16)

        left_layout.addWidget(
            self.rows
        )

        self.total = QLabel(
            "Всего окошечек: 144"
        )

        self.total.setWordWrap(True)

        left_layout.addWidget(
            self.total
        )

        left_layout.addWidget(
            self.section("ВЫДЕЛЕНИЕ")
        )

        select_all = QPushButton(
            "Выделить всё"
        )

        clear = QPushButton(
            "Снять выделение"
        )

        left_layout.addWidget(select_all)
        left_layout.addWidget(clear)

        left_layout.addStretch()

        hint = QLabel(
            "Нажми на окошечко мышкой.\n\n"
            "Удерживай Ctrl, чтобы выбрать "
            "несколько окошечек."
        )

        hint.setWordWrap(True)
        hint.setObjectName("muted")

        left_layout.addWidget(hint)

        workspace.addWidget(left)

        self.canvas = MosaicCanvas()

        workspace.addWidget(
            self.canvas, 1
        )

        right = self.panel(250)

        right_layout = QVBoxLayout(right)

        right_layout.setSpacing(12)

        right_layout.addWidget(
            self.section("СВОЙСТВА ОБЪЕКТА")
        )

        self.selection_label = QLabel(
            "Окошечко не выбрано"
        )

        self.selection_label.setWordWrap(True)

        right_layout.addWidget(
            self.selection_label
        )

        right_layout.addWidget(
            self.section("ЦВЕТ ОКОШЕЧКА")
        )

        set_color = QPushButton(
            "Выбрать цвет"
        )

        set_color.setObjectName("primary")

        reset_color = QPushButton(
            "Сбросить цвет"
        )

        right_layout.addWidget(set_color)
        right_layout.addWidget(reset_color)

        right_layout.addWidget(
            self.section("МАТЕРИАЛЫ")
        )

        note = QLabel(
            "Загрузка фотографий, видео "
            "и индивидуальные плейлисты "
            "будут добавлены в следующих "
            "этапах разработки."
        )

        note.setWordWrap(True)
        note.setObjectName("muted")

        right_layout.addWidget(note)

        right_layout.addStretch()

        workspace.addWidget(right)

        main.addLayout(workspace, 1)

        self.canvas.on_selection = (
            self.update_selection
        )

        self.columns.valueChanged.connect(
            self.update_grid
        )

        self.rows.valueChanged.connect(
            self.update_grid
        )

        self.format_box.currentIndexChanged.connect(
            self.update_format
        )

        select_all.clicked.connect(
            self.canvas.select_all
        )

        clear.clicked.connect(
            self.canvas.clear_selection
        )

        set_color.clicked.connect(
            self.choose_color
        )

        reset_color.clicked.connect(
            self.canvas.reset_colors
        )

        self.statusBar().showMessage(
            "MAHO STUDIO | Редактор сетки | 9 × 16"
        )

    def panel(self, width):

        frame = QFrame()

        frame.setObjectName("panel")
        frame.setFixedWidth(width)

        return frame

    def section(self, text):

        label = QLabel(text)

        label.setObjectName("section")
        label.setWordWrap(True)

        return label

    def update_grid(self):

        columns = self.columns.value()
        rows = self.rows.value()

        self.canvas.set_grid(
            columns, rows
        )

        count = columns * rows

        self.total.setText(
            f"Всего окошечек: {count}"
        )

        self.statusBar().showMessage(
            f"MAHO STUDIO | Сетка: "
            f"{columns} × {rows}"
        )

    def update_format(self, index):

        formats = [
            (9, 16),
            (16, 9),
            (1, 1),
            (4, 5)
        ]

        self.canvas.aspect = formats[index]

        self.canvas.update()

    def update_selection(self):

        selected = self.canvas.selected

        if not selected:

            text = "Окошечко не выбрано"

        elif len(selected) == 1:

            index = next(iter(selected))

            text = f"Окошечко № {index + 1}"

        else:

            text = (
                f"Выбрано окошечек: "
                f"{len(selected)}"
            )

        self.selection_label.setText(text)

    def choose_color(self):

        if not self.canvas.selected:

            self.statusBar().showMessage(
                "Сначала выбери окошечко"
            )

            return

        color = QColorDialog.getColor(
            QColor("#EF2145"),
            self,
            "Выбери цвет окошечка"
        )

        if color.isValid():

            self.canvas.apply_color(color)

            self.statusBar().showMessage(
                "Цвет применён"
            )


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("MAHO STUDIO")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)

    window = MahoStudio()

    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
