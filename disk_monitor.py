import subprocess
import re

def get_drive_type(drive_letter: str) -> str:
    try:
        # Use PowerShell to detect media type (SSD or HDD)
        ps_script = f"""
        $drive = Get-Partition -DriveLetter '{drive_letter}' | Get-Disk
        $drive.MediaType
        """
        result = subprocess.run(
            ["powershell", "-Command", ps_script],
            capture_output=True, text=True, check=True
        )
        media_type = result.stdout.strip()
        return media_type if media_type else "UNKNOWN"
    except subprocess.CalledProcessError:
        return "UNKNOWN"

def get_physical_drive_from_letter(letter):
    try:
        ps_script = f"""
        $drive = Get-WmiObject Win32_LogicalDisk -Filter "DeviceID='{letter}'"
        $partition = $drive.GetRelated("Win32_DiskPartition")
        $disk = $partition | ForEach-Object {{ $_.GetRelated("Win32_DiskDrive") }}
        $disk.DeviceID
        """
        result = subprocess.check_output(["powershell", "-Command", ps_script], stderr=subprocess.DEVNULL)
        output = result.decode().strip()
        if output:
            return output.split("\\")[-1].replace("PhysicalDrive", "\\\\.\\PhysicalDrive")
        return None
    except Exception as e:
        print(f"Error mapping logical drive {letter} to physical drive: {e}")
        return None

def get_physical_drive_index(logical_drive: str) -> int or None:
    try:
        result = subprocess.run(
            ["wmic", "logicaldisk", "where", f"DeviceID='{logical_drive}'", "associators", "of", f"{{Win32_LogicalDisk.DeviceID='{logical_drive}'}}", "where", "AssocClass=Win32_LogicalDiskToPartition"],
            capture_output=True, text=True, check=True
        )
        output = result.stdout

        # Extract partition name (like "Disk #0, Partition #1")
        match = re.search(r"Disk #(\d+), Partition #\d+", output)
        if match:
            return int(match.group(1))
    except subprocess.CalledProcessError as e:
        print(f"Error mapping logical drive {logical_drive} to physical drive: {e}")
    return None


def check_smart_health(device: str) -> dict:
    original_device = device.strip()

    # Normalize and convert logical drives (e.g., C:\ or C:) to physical device
    logical_match = re.match(r'^([A-Z]):\\?$', original_device, re.IGNORECASE)
    if logical_match:
        drive_letter = logical_match.group(1) + ':'
        physical_drive = get_physical_drive_from_letter(drive_letter)
        if physical_drive:
            device = physical_drive

    try:
        result = subprocess.run(
            ["smartctl", "-H", device],
            capture_output=True, text=True, check=True
        )
        health_output = result.stdout
        health_line = next((line for line in health_output.splitlines() if "SMART overall-health self-assessment test result" in line), None)
        health_status = health_line.split(":")[-1].strip() if health_line else "UNKNOWN"
        return {"health": health_status, "raw_output": health_output}
    except subprocess.CalledProcessError as e:
        print(f"Error checking SMART health for {device}: {e}")
        return {"health": "UNKNOWN", "raw_output": e.output}