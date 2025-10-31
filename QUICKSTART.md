# Quick Start Guide

## Installation

```bash
# Run the installation script
./install.sh
```

This will:
- Create a virtual environment using uv
- Install psutil dependency
- Make scripts executable

## Testing (Recommended First Step)

### Terminal 1: Start the RAM monitor
```bash
# Run with sudo to allow killing processes
sudo ./ram_monitor.py
```

You'll see:
```
RAM Monitor running...
Total RAM: 7.87 GB
Threshold: 7.50 GB
Monitoring interval: 2s
```

### Terminal 2: Run the test program
```bash
# Basic test - consumes RAM until killed
./ram_hog_test.py

# Or consume RAM faster for quick testing
./ram_hog_test.py 5 200 0.5
# Args: target_gb chunk_mb delay_seconds
```

**Expected behavior:**
1. Test program gradually consumes RAM
2. When total system RAM exceeds 7.5 GB, the monitor kills it
3. You'll see logs in Terminal 1 showing the kill

## Install as System Service (Auto-start on boot)

```bash
# Copy service file
sudo cp ram-monitor.service /etc/systemd/system/

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable ram-monitor.service
sudo systemctl start ram-monitor.service

# Check it's running
sudo systemctl status ram-monitor.service
```

## View Logs

```bash
# Real-time logs
sudo journalctl -u ram-monitor.service -f

# Recent logs
sudo journalctl -u ram-monitor.service -n 100
```

## Uninstall Service

```bash
sudo systemctl stop ram-monitor.service
sudo systemctl disable ram-monitor.service
sudo rm /etc/systemd/system/ram-monitor.service
sudo systemctl daemon-reload
```

## Configuration

Edit `ram_monitor.py` line 18-20:

```python
RAM_THRESHOLD_GB = 7.5          # Change this value
CHECK_INTERVAL_SECONDS = 2      # How often to check
```

After changing, restart the service:
```bash
sudo systemctl restart ram-monitor.service
```

## Troubleshooting

**Monitor won't kill processes:**
- Make sure you're running as root: `sudo ./ram_monitor.py`

**Service won't start:**
```bash
sudo systemctl status ram-monitor.service
sudo journalctl -u ram-monitor.service -n 50
```

**Check if psutil is installed:**
```bash
.venv/bin/python3 -c "import psutil; print(psutil.__version__)"
```

## Safety Features

The monitor protects:
- System processes (systemd, init, sshd)
- Root processes with PID < 1000
- The RAM monitor itself

It only kills user processes consuming the most memory.
