import sys
import backend
import database

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTableWidget, QTableWidgetItem, QHeaderView,
    QPushButton, QMessageBox, QProgressBar
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor


class DriveHealthMonitor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DrivePulse – Keeping Your Storage Alive!")
        self.setGeometry(300, 100, 800, 500)

        # Central widget & layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Title
        title_label = QLabel("Drive Health Monitoring SYSTEM")
        title_label.setFont(QFont("Times New Roman", 24, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("background-color: #3d5a80; color: white; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(title_label)

        # Table setup
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Driver", "Capacity", "Usage", "Health", "Type"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        # Storage usage & status
        bottom_layout = QHBoxLayout()
        usage_label = QLabel("Storage Usage:")
        usage_label.setFont(QFont("Times New Roman", 14, QFont.Bold))

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(45)  # Example percentage
        self.progress_bar.setFormat("%p%")

        bottom_layout.addWidget(usage_label)
        bottom_layout.addWidget(self.progress_bar)
        main_layout.addLayout(bottom_layout)

        # Status label
        self.status_label = QLabel("No Issues Detected")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: green;")
        main_layout.addWidget(self.status_label)

        # Refresh button
        buttons_layout = QHBoxLayout()
        refresh_button = QPushButton("Refresh")
        refresh_button.setFont(QFont("Arial", 14, QFont.Bold))
        refresh_button.setStyleSheet("background-color: #3d5a80; color: white; padding: 8px; border-radius: 5px;")
        refresh_button.clicked.connect(self.fetch_drive_health)

        buttons_layout.addWidget(refresh_button)
        main_layout.addLayout(buttons_layout)

        self.setStyleSheet("background-color: #F5F5F5;")
        self.fetch_drive_health()  # Fetch data on startup

        view_logs_button = QPushButton("View Logs")
        view_logs_button.setFont(QFont("Arial", 11, QFont.Bold))
        view_logs_button.setFixedSize(100, 30)
        view_logs_button.setStyleSheet("background-color: #98c1d9; color: black; border-radius: 5px;")
        view_logs_button.clicked.connect(self.show_recent_logs)
        main_layout.addWidget(view_logs_button, alignment=Qt.AlignRight)

    def fetch_drive_health(self):
        # Fetch drive health data directly from the backend function.
        try:
            data = backend.check_drive_health()
            print("Backend Data:", data)  # Debugging output
            self.update_drive_table(data)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to fetch data: {e}")

    def update_drive_table(self, data):
        # Update the table with fetched drive health data for multiple drives.
        drives = data.get("drives", [])

        self.table.setRowCount(len(drives))  # Set correct number of rows

        for row, drive in enumerate(drives):
            device = drive.get("driver", "Unknown")
            health_status = drive.get("health")
            media_type = drive.get("type")
            self.table.setItem(row, 4, QTableWidgetItem(media_type))

            item_health = QTableWidgetItem(health_status)

            if "Issue" in health_status:
                item_health.setForeground(QColor("red"))
                self.status_label.setText("Drive Issues Detected!")
                self.status_label.setStyleSheet("color: red;")
            elif health_status.upper() == "UNKNOWN":
                item_health.setForeground(QColor("orange"))
            else:
                item_health.setForeground(QColor("green"))
                self.status_label.setText("No Issues Detected")
                self.status_label.setStyleSheet("color: green;")

            self.table.setItem(row, 0, QTableWidgetItem(device))  # Identifier
            self.table.setItem(row, 1, QTableWidgetItem(drive.get("capacity")))  # Capacity
            self.table.setItem(row, 2, QTableWidgetItem(drive.get("usage")))  # Usage
            self.table.setItem(row, 3, item_health)  # Health
            self.table.setItem(row, 4, QTableWidgetItem(media_type))  # Type (updated to use drive's type)

        self.table.viewport().update()  # Force UI refresh for table changes
        QApplication.processEvents()  # Process pending UI updates

    def show_recent_logs(self):
        try:
            logs = database.get_recent_logs()
            if not logs:
                QMessageBox.information(self, "Logs", "No logs available.")
                return

            msg = "\n".join(
                [f"{device} – {percent_used}% used at {log_time}" for device, percent_used, log_time in logs])
            QMessageBox.information(self, "Recent Logs", msg)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load logs: {e}")


def main():
    app = QApplication(sys.argv)
    window = DriveHealthMonitor()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()