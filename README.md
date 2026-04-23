# Network Device Backup Tool

A Python-based automation tool to backup configurations from multiple network devices via SSH.

## Features
- **Multithreading:** High-speed backup for large numbers of devices.
- **Excel Integration:** Easily load device lists from Excel files.
- **Real-time UI:** Built with Tkinter, featuring status logging and color-coded results.
- **Secure Connections:** Utilizes Netmiko for robust SSH communication.

## Installation
1. Clone the repository.
2. Create a virtual environment: `python -m venv .venv`
3. Activate the environment and install dependencies:
   ```bash
   pip install -r requirements.txt  
   ```
## 🧩 System Logic & Workflow
The application follows a structured automation workflow:
1. **Data Ingestion:** Reads device information (Hostname, Host, Device Type) from an Excel file.
2. **Validation:** Normalizes the device list and checks for valid input.
3. **Execution:**
   - Initiates SSH connections using `Netmiko` in a multithreaded environment.
   - Write configuration 
   - Check SCP server is on or not
   - Check the file running-config in device, download it to PC, then compare the file size to ensure data integrity
4. **Reporting:** Updates the UI with real-time status (Success/Failed) and logs the results.

## 📊 Device List Format (Excel)
To ensure the tool operates correctly, your Excel file should follow this structure:

| Column Name | Description | Example                |
|-------------|-------------|------------------------|
| **hostname** | Unique name of the device | `Edge-Router-01`       |
| **host** | IP Address or FQDN | `10.10.10.10`          |
| **device_type** | Netmiko device type | `cisco_ios` |
