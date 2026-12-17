"""Small desktop interface for local scans and explicit quarantine actions."""
from __future__ import annotations
import csv
import sys
import threading
from pathlib import Path
from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QLabel,
    QDialog, QHeaderView, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPushButton, QProgressBar, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from .core.scanner import Scanner
from .core.signatures import SignatureDatabase
from .database.history import ScanHistory
from .database.paths import default_data_dir
from .vault.quarantine import Quarantine

class Worker(QObject):
    progress = Signal(str, int)
    finished = Signal(object, object)

    def __init__(self, roots, signatures):
        super().__init__()
        self.roots = roots
        self.signatures = signatures
        self.cancel_event = threading.Event()

    def run(self):
        summary = Scanner(self.signatures).scan(self.roots, cancel=self.cancel_event,
            progress=lambda path, count, total: self.progress.emit(path, count))
        self.finished.emit(summary, self.roots)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("COMBAT130 — Local File Scanner")
        self.resize(900, 600)
        self.history = ScanHistory()
        self.signatures = SignatureDatabase()
        self.worker = None
        self.thread = None
        root = QWidget()
        layout = QVBoxLayout(root)
        title = QLabel("COMBAT130   |   Detect. Defend. Dominate.")
        title.setStyleSheet("font-size: 22px; font-weight: 700; padding: 10px")
        layout.addWidget(title)
        self.notice = QLabel("Early alpha · local scanning only · not a replacement for Microsoft Defender · no signatures loaded")
        self.notice.setWordWrap(True)
        self.notice.setStyleSheet("color: #a65b00; padding: 6px")
        layout.addWidget(self.notice)
        buttons = QHBoxLayout()
        self.quick = QPushButton("Quick Scan (Downloads)")
        self.full = QPushButton("Full Scan (system drive)")
        self.custom = QPushButton("Choose Folder…")
        self.file_scan = QPushButton("Scan File…")
        self.load_signatures = QPushButton("Load Hashes…")
        self.vault_button = QPushButton("Vault…")
        self.history_button = QPushButton("History…")
        self.cancel = QPushButton("Cancel Scan")
        self.export = QPushButton("Export Findings CSV…")
        self.quarantine = QPushButton("Quarantine Selected…")
        for button in (self.quick, self.full, self.custom, self.file_scan):
            buttons.addWidget(button)
        layout.addLayout(buttons)
        tools = QHBoxLayout()
        for button in (self.load_signatures, self.vault_button, self.history_button,
                       self.cancel, self.quarantine, self.export):
            tools.addWidget(button)
        layout.addLayout(tools)
        self.status = QLabel("Ready. First run may report many inaccessible system files.")
        layout.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Result", "Path", "SHA-256", "Reason"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        self.setCentralWidget(root)
        self.quick.clicked.connect(self.quick_scan)
        self.full.clicked.connect(self.full_scan)
        self.custom.clicked.connect(self.custom_scan)
        self.file_scan.clicked.connect(self.file_scan_dialog)
        self.load_signatures.clicked.connect(self.load_signature_file)
        self.vault_button.clicked.connect(self.open_vault)
        self.history_button.clicked.connect(self.show_history)
        self.cancel.clicked.connect(self.cancel_scan)
        self.export.clicked.connect(self.export_csv)
        self.quarantine.clicked.connect(self.quarantine_selected)
        self.cancel.setEnabled(False)
        self.quarantine.setEnabled(False)

    def begin(self, roots):
        self.set_busy(True)
        self.table.setRowCount(0)
        self.status.setText("Starting scan…")
        self.thread = QThread(self)
        self.worker = Worker(roots, self.signatures)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    def quick_scan(self):
        downloads = Path.home() / "Downloads"
        self.begin([downloads if downloads.is_dir() else Path.home()])

    def full_scan(self):
        drive = Path(Path.home().anchor or "C:/")
        answer = QMessageBox.question(self, "Full scan", f"Scan {drive}? This may take a long time and encounter protected files.")
        if answer == QMessageBox.StandardButton.Yes:
            self.begin([drive])

    def custom_scan(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose a folder to scan")
        if folder:
            self.begin([Path(folder)])

    def file_scan_dialog(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Choose a file to scan")
        if filename:
            self.begin([Path(filename)])

    def load_signature_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Load local SHA-256 signatures", "", "Text files (*.txt *.csv);;All files (*.*)")
        if not filename:
            return
        try:
            updated = SignatureDatabase.from_file(filename)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not load signatures", str(exc))
            return
        self.signatures = updated
        self.notice.setText(f"Early alpha · local scanning only · not a replacement for Microsoft Defender · {len(updated)} local hash signature(s) loaded")
        QMessageBox.information(self, "Signatures loaded", f"Loaded {len(updated)} local hash signature(s). These have not been independently verified.")

    def show_history(self):
        rows = self.history.recent(20)
        if not rows:
            QMessageBox.information(self, "Scan history", "No scans have been recorded yet.")
            return
        text = "\n".join(f"#{r[0]} · {r[1]} · {r[3]} scanned · {r[4]} finding(s) · {r[5]} issue(s)" for r in rows)
        QMessageBox.information(self, "Recent scan history", text)

    def open_vault(self):
        vault = Quarantine(history=self.history)
        dialog = QDialog(self)
        dialog.setWindowTitle("COMBAT130 Vault")
        dialog.resize(700, 400)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Vault content is not encrypted and remains accessible to this Windows account."))
        listing = QListWidget()
        for item in vault.list_items():
            if item[-1] == "stored":
                row = QListWidgetItem(f"{item[3]} · {item[1]} · SHA-256 {item[2]}")
                row.setData(256, item[0])
                listing.addItem(row)
        layout.addWidget(listing)
        actions = QHBoxLayout()
        restore = QPushButton("Restore…")
        delete = QPushButton("Delete Permanently…")
        actions.addWidget(restore)
        actions.addWidget(delete)
        layout.addLayout(actions)

        def selected_id():
            current = listing.currentItem()
            return current.data(256) if current else None

        def refresh():
            listing.clear()
            for item in vault.list_items():
                if item[-1] == "stored":
                    row = QListWidgetItem(f"{item[3]} · {item[1]} · SHA-256 {item[2]}")
                    row.setData(256, item[0])
                    listing.addItem(row)

        def do_restore():
            item_id = selected_id()
            if not item_id:
                return
            if QMessageBox.question(dialog, "Restore file", "Restore this file to its original path? The destination must not already exist.") != QMessageBox.StandardButton.Yes:
                return
            try:
                target = vault.restore(item_id, confirm=True)
                QMessageBox.information(dialog, "Restored", f"Restored to:\n{target}")
                refresh()
            except Exception as exc:
                QMessageBox.critical(dialog, "Restore failed", str(exc))

        def do_delete():
            item_id = selected_id()
            if not item_id:
                return
            if QMessageBox.warning(dialog, "Delete permanently", "Permanently delete this quarantined file? This cannot be undone.", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
                return
            try:
                vault.delete(item_id, confirm=True)
                refresh()
            except Exception as exc:
                QMessageBox.critical(dialog, "Delete failed", str(exc))

        restore.clicked.connect(do_restore)
        delete.clicked.connect(do_delete)
        dialog.exec()

    def cancel_scan(self):
        if self.worker:
            self.worker.cancel_event.set()
            self.status.setText("Cancellation requested…")

    def on_progress(self, path, count):
        self.status.setText(f"Scanned {count} file(s): {path}")

    def on_finished(self, summary, roots):
        try:
            scan_id = self.history.add_scan(roots, summary)
        except OSError:
            scan_id = None
        results = summary.detections + summary.errors
        for result in results:
            row = self.table.rowCount()
            self.table.insertRow(row)
            reason = result.signature_name or "; ".join(f.description for f in result.findings) or result.error or result.status
            for col, value in enumerate((result.status, result.path, result.sha256 or "", reason)):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))
        self.status.setText(f"Scan complete: {summary.scanned} file(s), {len(summary.detections)} finding(s), {len(summary.errors)} issue(s). History ID: {scan_id or 'not saved'}.")
        if summary.cancelled:
            self.status.setText("Scan cancelled. " + self.status.text())
        self.set_busy(False)
        self.quarantine.setEnabled(bool(summary.detections))

    def set_busy(self, busy):
        for button in (self.quick, self.full, self.custom, self.file_scan, self.load_signatures,
                       self.vault_button, self.history_button, self.export):
            button.setEnabled(not busy)
        self.cancel.setEnabled(busy)
        self.progress.setVisible(busy)

    def quarantine_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a finding", "Select a detected file first.")
            return
        path = Path(self.table.item(row, 1).text())
        if self.table.item(row, 0).text() not in {"signature_match", "heuristic"}:
            QMessageBox.information(self, "Not a finding", "Only a detected file can be quarantined.")
            return
        if QMessageBox.warning(self, "Quarantine file", f"Move this file into the local vault?\n\n{path}\n\nOnly proceed if you are confident this file should be isolated.", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        try:
            item_id = Quarantine(history=self.history).isolate(path)
            self.table.item(row, 0).setText("quarantined")
            QMessageBox.information(self, "Quarantined", f"File isolated. Vault record: {item_id}")
        except Exception as exc:
            QMessageBox.critical(self, "Quarantine failed", str(exc))

    def export_csv(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Export findings", "combat130-findings.csv", "CSV files (*.csv)")
        if not filename:
            return
        try:
            with open(filename, "w", newline="", encoding="utf-8-sig") as out:
                writer = csv.writer(out)
                writer.writerow([self.table.horizontalHeaderItem(i).text() for i in range(4)])
                for row in range(self.table.rowCount()):
                    writer.writerow([self.table.item(row, col).text() if self.table.item(row, col) else "" for col in range(4)])
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
