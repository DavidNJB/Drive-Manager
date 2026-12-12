# DrivePulse – Drive Health Monitoring System

A Windows desktop app built with Python and PyQt5 that shows the status of your storage drives in one window: capacity, usage, drive type (SSD or HDD) and SMART health. It also logs drive usage to a local SQLite database so you can look back at recent readings.

## Features

- Lists every mounted drive with its **capacity** and **usage percentage**
- Detects whether each drive is an **SSD or HDD**
- Reads **SMART health status** through `smartctl` (smartmontools)
- Color-coded health column (green for healthy, orange for unknown, red for problems)
- **Refresh** button to re-scan all drives
- **View Logs** button to see recent usage readings
- Usage history stored in a local **SQLite** database

## Tech stack

- Python 3
- [PyQt5](https://pypi.org/project/PyQt5/) for the GUI
- [psutil](https://pypi.org/project/psutil/) for disk partitions and usage
- [smartmontools](https://www.smartmontools.org/) (`smartctl`) for SMART data
- SQLite (`sqlite3`, standard library) for logging
- PowerShell and WMI for mapping drive letters to physical disks

## Requirements

- Windows 10 or 11
- Python 3.8 or newer
- [smartmontools](https://www.smartmontools.org/) installed and available on your `PATH`
- Administrator rights (needed to read SMART data from physical drives)

## Installation

```bash
git clone https://github.com/DavidNJB/drive-manager.git
cd drive-manager
pip install PyQt5 psutil
```

Then install smartmontools from the [official download page](https://www.smartmontools.org/wiki/Download) and confirm it works:

```bash
smartctl --version
```

## Usage

Open Command Prompt **as Administrator**, go to the project folder and run:

```bash
python main.py
```

The window opens and scans your drives automatically. Click **Refresh** to scan again, or **View Logs** to see the most recent usage readings.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Entry point: runs a health check, then launches the GUI |
| `frontend.py` | PyQt5 window, drive table, buttons and log viewer |
| `backend.py` | Collects drive info (capacity, usage, type) and combines it with SMART results |
| `disk_monitor.py` | Maps drive letters to physical disks and runs `smartctl` |
| `database.py` | Creates the SQLite database and saves and reads usage logs |

## How it works

1. `backend.py` uses `psutil` to list partitions and read capacity and usage.
2. PowerShell and WMI map each drive letter to its physical disk and media type.
3. `disk_monitor.py` runs `smartctl -H` on the physical disk and parses the overall health result.
4. `database.py` saves a usage snapshot for each drive to `drive_health.db`.
5. `frontend.py` displays everything in a table.

## Limitations

- Windows only
- SMART health requires smartmontools and an administrator terminal
- Some drives (such as USB enclosures or virtual drives) may not report SMART data and will show as `UNKNOWN`
- The "Storage Usage" progress bar is a placeholder and is not yet connected to real data

## Ideas for improvement

- Show real total storage usage in the progress bar
- Auto-refresh on a timer
- Alerts when a drive reports a failing health status
- Charts of usage over time from the saved logs
- Linux and macOS support

## Author

[DavidNJB](https://github.com/DavidNJB)
