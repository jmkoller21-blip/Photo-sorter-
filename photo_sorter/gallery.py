"""PySide6 gallery: review groups, override decisions, then apply."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget, QFileDialog,
)

from . import apply as ap
from .index import build_index, save_index
from .loader import discover, load_rgb

THUMB = QSize(160, 160)
COLORS = {"keep": "#2e7d32", "reject": "#c62828", "unsorted": "#555555"}


def _to_pixmap(rgb: np.ndarray) -> QPixmap:
    h, w, _ = rgb.shape
    img = QImage(rgb.tobytes(), w, h, 3 * w, QImage.Format.Format_RGB888).copy()
    return QPixmap.fromImage(img)


class Gallery(QMainWindow):
    FILTERS = ["All", "Blurry only", "Keep", "Reject", "Unsorted"]

    def __init__(self, folder: Path | None = None):
        super().__init__()
        self.setWindowTitle("Photo Sorter")
        self.resize(1100, 760)
        self.folder: Path | None = None
        self.index: dict = {"photos": []}

        self.open_btn = QPushButton("Open shoot...")
        self.analyze_btn = QPushButton("Analyze")
        self.filter_box = QComboBox()
        self.filter_box.addItems(self.FILTERS)
        self.status = QLabel("Open a shoot folder to begin.")
        self.grid = QListWidget()
        self.grid.setViewMode(QListWidget.ViewMode.IconMode)
        self.grid.setIconSize(THUMB)
        self.grid.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.grid.setSpacing(8)
        self.grid.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)

        self.keep_btn = QPushButton("Keep (K)")
        self.reject_btn = QPushButton("Reject (R)")
        self.unsorted_btn = QPushButton("Unsort (U)")
        self.apply_btn = QPushButton("Apply...")

        top = QHBoxLayout()
        for w in (self.open_btn, self.analyze_btn, QLabel("Show:"), self.filter_box):
            top.addWidget(w)
        top.addStretch(1)

        bottom = QHBoxLayout()
        for w in (self.keep_btn, self.reject_btn, self.unsorted_btn):
            bottom.addWidget(w)
        bottom.addStretch(1)
        bottom.addWidget(self.apply_btn)

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.grid, 1)
        layout.addLayout(bottom)
        layout.addWidget(self.status)
        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

        self.open_btn.clicked.connect(self.choose_folder)
        self.analyze_btn.clicked.connect(self.analyze)
        self.filter_box.currentIndexChanged.connect(self.refresh)
        self.keep_btn.clicked.connect(lambda: self.set_selected("keep"))
        self.reject_btn.clicked.connect(lambda: self.set_selected("reject"))
        self.unsorted_btn.clicked.connect(lambda: self.set_selected("unsorted"))
        self.apply_btn.clicked.connect(self.apply)
        self.grid.itemDoubleClicked.connect(self.preview)

        if folder:
            self.load_folder(folder)

    # --- folder handling ---
    def choose_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Choose shoot folder")
        if path:
            self.load_folder(Path(path))

    def load_folder(self, folder: Path):
        self.folder = folder
        try:
            self.index = ap.load_index(folder)
            self.status.setText(f"Loaded {len(self.index['photos'])} photos from {folder.name}.")
        except FileNotFoundError:
            self.index = {"photos": []}
            self.status.setText(f"{folder.name}: not analyzed yet. Click Analyze.")
        self.refresh()

    def analyze(self):
        if not self.folder:
            return
        self.status.setText("Analyzing...")
        QApplication.processEvents()
        tagger = _load_tagger()
        self.index = build_index(self.folder, tagger=tagger)
        save_index(self.folder, self.index)
        self.status.setText(f"Analyzed {len(self.index['photos'])} photos.")
        self.refresh()

    # --- grid ---
    def refresh(self):
        self.grid.clear()
        mode = self.filter_box.currentText()
        for photo in self.index["photos"]:
            if mode == "Blurry only" and not photo["blurry"]:
                continue
            if mode in ("Keep", "Reject", "Unsorted") and photo["decision"] != mode.lower():
                continue
            item = QListWidgetItem(self._thumb_icon(photo), self._label(photo))
            item.setData(Qt.ItemDataRole.UserRole, photo["file"])
            item.setForeground(Qt.GlobalColor.white)
            item.setToolTip(self._tooltip(photo))
            item.setBackground(_qcolor(COLORS[photo["decision"]]))
            self.grid.addItem(item)

    def _thumb_icon(self, photo) -> QIcon:
        try:
            rgb = load_rgb(self.folder / photo["file"], max_side=THUMB.width())
            return QIcon(_to_pixmap(rgb))
        except Exception:
            return QIcon()

    @staticmethod
    def _label(photo) -> str:
        flags = []
        if photo["blurry"]:
            flags.append("blurry")
        if photo.get("group_best"):
            flags.append("best in group")
        return photo["file"] + ("\n" + ", ".join(flags) if flags else "")

    @staticmethod
    def _tooltip(photo) -> str:
        tags = ", ".join(photo.get("tags", [])) or "no tags"
        return f"sharpness {photo['sharpness']}, group {photo['group']}, {tags}"

    # --- decisions ---
    def set_selected(self, decision: str):
        if not self.folder:
            return
        for item in self.grid.selectedItems():
            ap.set_decision(self.index, item.data(Qt.ItemDataRole.UserRole), decision)
        save_index(self.folder, self.index)
        self.refresh()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_K:
            self.set_selected("keep")
        elif key == Qt.Key.Key_R:
            self.set_selected("reject")
        elif key == Qt.Key.Key_U:
            self.set_selected("unsorted")
        else:
            super().keyPressEvent(event)

    def preview(self, item: QListWidgetItem):
        from PySide6.QtWidgets import QDialog
        dlg = QDialog(self)
        dlg.setWindowTitle(item.data(Qt.ItemDataRole.UserRole))
        label = QLabel()
        rgb = load_rgb(self.folder / item.data(Qt.ItemDataRole.UserRole), max_side=1200)
        label.setPixmap(_to_pixmap(rgb))
        lay = QVBoxLayout(dlg)
        lay.addWidget(label)
        dlg.exec()

    # --- apply ---
    def apply(self):
        if not self.folder:
            return
        plan = ap.build_plan(self.folder, self.index)
        if not plan.copies:
            QMessageBox.information(self, "Nothing to apply", "No photos are marked keep or reject.")
            return
        answer = QMessageBox.question(
            self, "Apply sorting",
            plan.summary() + "\n\nFiles will be COPIED. Originals are not changed. Continue?")
        if answer == QMessageBox.StandardButton.Yes:
            done = ap.apply_plan(plan)
            self.status.setText(f"Copied {done} files into Keep/ and Reject/.")


def _qcolor(hex_value: str):
    from PySide6.QtGui import QColor
    return QColor(hex_value)


def _load_tagger():
    """Enable tagging only when a model is present next to the app data."""
    model = Path.home() / ".photo_sorter" / "model.onnx"
    labels = Path.home() / ".photo_sorter" / "labels.txt"
    if model.exists() and labels.exists():
        from .tagging import Tagger
        return Tagger(model, labels)
    return None


def run(folder: str | None = None) -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    win = Gallery(Path(folder).expanduser().resolve() if folder else None)
    win.show()
    return app.exec()
