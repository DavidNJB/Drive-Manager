import subprocess
import shutil
import psutil
import platform
import json
import re
import disk_monitor
import database

def get_drive_type_and_physical(device_letter):
    # Example: Map logical drive to physical drive using PowerShell
    cmd = f"powershell -Command Get-WmiObject -Query \"SELECT * FROM Win32_DiskDrive WHERE DeviceID = '{device_letter}'\""
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    output, error = process.communicate()
    print(f"Output of PowerShell command: {output.decode()}")  # Check output for accuracy
    print(f"Error of PowerShell command: {error.decode()}")  # Check any errors

    # Logic for physical drive mapping...
    return physical_drive

def get_smart_data(device, media_type):

    # Fetches SMART data including health status using disk_monitor.
    if media_type == "SSD" or media_type == "HDD":
        smart_info = disk_monitor.check_smart_health(device)
    else:
        smart_info = disk_monitor.check_smart_health(device)

    return {
        "device": device,
        "health": smart_info.get("health", "Unknown"),
        "type": media_type,
        "warnings": smart_info.get("warnings", []),
        "errors": smart_info.get("errors", []),
    }
def get_drive_type_and_physical(device_letter):
    if platform.system() != "Windows":
        return "Unknown", None

    try:
        letter = device_letter.replace("\\", "").replace(":", "")
        mapping_cmd = 'wmic path Win32_LogicalDiskToPartition get Antecedent,Dependent'
        result = subprocess.run(mapping_cmd, shell=True, capture_output=True, text=True)
        mapping_output = result.stdout

        logical_to_disk = {}
        for line in mapping_output.splitlines():
            match = re.search(r'Disk #(\d+), Partition #\d+.*DeviceID="([A-Z]:)"', line)
            if match:
                disk_num, drive_letter = match.groups()
                logical_to_disk[drive_letter + "\\"] = disk_num

        disk_num = logical_to_disk.get(device_letter)
        if disk_num is None:
            return "Unknown", None

        # Get MediaType info
        media_cmd = 'powershell -Command "Get-PhysicalDisk | Select-Object DeviceID, MediaType | ConvertTo-Json"'
        media_result = subprocess.run(media_cmd, shell=True, capture_output=True, text=True)
        disks_info = json.loads(media_result.stdout)

        if isinstance(disks_info, dict):  # Only one disk
            disks_info = [disks_info]

        media_type = "Unknown"
        for disk in disks_info:
            if str(disk.get("DeviceID")) == disk_num:
                media_type = disk.get("MediaType", "Unknown")
                break

        physical_path = f"\\\\.\\PhysicalDrive{disk_num}"
        return media_type, physical_path

    except Exception as e:
        print(f"Error detecting media type or path: {e}")
        return "Unknown", None

def get_available_disks():
    #Retrieves disk details including identifier, type, health, capacity, and usage.
    disks = []

    for partition in psutil.disk_partitions(all=True):
        if "cdrom" in partition.opts or not partition.fstype:
            continue  # Skip CD-ROM or unmounted partitions

        device = partition.device

        # Get disk usage stats
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            capacity = f"{round(usage.total / (1024 ** 3), 2)} GB"
            usage_percent = f"{usage.percent}%"
        except Exception as e:
            print(f"Error fetching disk usage for {device}: {e}")
            capacity = "Unknown"
            usage_percent = "Unknown"

        # Determine drive type
        media_type, physical_path = get_drive_type_and_physical(device)

        # Get SMART health status using disk_monitor
        smart_info = get_smart_data(device, media_type)

        disks.append({
            "driver": device,
            "capacity": capacity,
            "usage": usage_percent,
            "type": media_type,
            "health": smart_info.get("health", "Unknown"),
            "warnings": smart_info.get("warnings", []),
            "errors": smart_info.get("errors", [])
        })

    print("Detected Disks:", disks)
    return disks

def check_drive_health():
    # Scans all drives and fetches SMART health.
    disks = get_available_disks()

    if not disks:
        print("No disks found.")
        return {"error": "No storage devices found.", "drives": []}
    try:
        database.log_drive_health()
    except Exception as e:
        print(f"Error logging drive health: {e}")

    print("Final Drive Data:", disks)
    return {"drives": disks}


if __name__ == "__main__":
    result = check_drive_health()
    print(json.dumps(result, indent=4))