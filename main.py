from backend import check_drive_health
from frontend import DriveHealthMonitor
from PyQt5.QtWidgets import QApplication
import database
import sys

def main():
    # Check drive health before launching the UI
    health_data = check_drive_health()

    if "error" in health_data:
        print("Error:", health_data["error"])  # Handle errors properly
    else:
        print("SMART Data:", health_data.get("attributes", {}))  # Get SMART attributes
        print("Health Status:", health_data.get("overall_health", "UNKNOWN"))
        print("Warnings:", health_data.get("warnings", []))

    # Launch the PyQt5 application
    app = QApplication(sys.argv)
    window = DriveHealthMonitor()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
