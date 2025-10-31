# RAM Stopper

A system-level RAM monitor that prevents system crashes by automatically killing processes when RAM usage exceeds a configurable threshold (default: 7.5 GB).

## Features

- Monitors total system RAM usage every 2 seconds
- Automatically kills the largest memory-consuming process when threshold is exceeded
- Protects critical system processes (systemd, init, sshd, etc.)
- Logs all actions for auditing
- Can run as a systemd service for automatic startup

## Files

- `ram_monitor.py` - Main RAM monitoring daemon
- `ram-monitor.service` - Systemd service configuration
- `ram_hog_test.py` - Test program to verify the monitor works

## Installation

### Option 1: Run Manually (Quick Test)

```bash
# Install required Python package
pip3 install psutil

# Run the monitor (requires sudo to kill processes)
sudo python3 ram_monitor.py
```

### Option 2: Install as Systemd Service (Recommended)

```bash
# Install required Python package
sudo pip3 install psutil

# Copy service file to systemd directory
sudo cp ram-monitor.service /etc/systemd/system/

# Reload systemd to recognize the new service
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable ram-monitor.service

# Start the service now
sudo systemctl start ram-monitor.service

# Check service status
sudo systemctl status ram-monitor.service

# View logs
sudo journalctl -u ram-monitor.service -f
```

## Configuration

Edit `ram_monitor.py` to adjust settings:

```python
RAM_THRESHOLD_GB = 7.5          # Kill processes when RAM exceeds this
CHECK_INTERVAL_SECONDS = 2      # How often to check RAM
LOG_FILE = "/var/log/ram_monitor.log"
```

## Testing

### Test 1: Basic Functionality Test

Run the RAM monitor in one terminal:

```bash
sudo python3 ram_monitor.py
```

Run the test program in another terminal:

```bash
python3 ram_hog_test.py
```

The test program will gradually consume RAM. When it exceeds 7.5 GB, the monitor should kill it.

### Test 2: Aggressive Test

Consume RAM faster for quicker testing:

```bash
# Usage: ram_hog_test.py [target_gb] [chunk_mb] [delay_seconds]
python3 ram_hog_test.py 5 200 0.5
```

This allocates 200 MB every 0.5 seconds.

### Test 3: Verify Service is Running

```bash
# Check if service is active
sudo systemctl is-active ram-monitor.service

# View real-time logs
sudo journalctl -u ram-monitor.service -f

# View recent logs
sudo journalctl -u ram-monitor.service -n 50
```

## How It Works

1. **Monitoring Loop**: Every 2 seconds, checks total system RAM usage
2. **Threshold Check**: If RAM > 7.5 GB, identifies the largest killable process
3. **Protection**: Skips critical system processes and those owned by root with PID < 1000
4. **Termination**: Sends SIGTERM first, then SIGKILL if needed
5. **Logging**: Records all kills to `/var/log/ram_monitor.log` (or console)

## Process Selection

The monitor kills processes in this order:
1. Largest memory consumer first
2. Skips protected processes:
   - System processes (systemd, init, sshd)
   - The RAM monitor itself
   - Root processes with PID < 1000

## Logs

When running as a service, logs are available via:
```bash
sudo journalctl -u ram-monitor.service -f
```

When running manually with sudo, logs go to:
```
/var/log/ram_monitor.log
```

## Uninstallation

```bash
# Stop the service
sudo systemctl stop ram-monitor.service

# Disable auto-start
sudo systemctl disable ram-monitor.service

# Remove service file
sudo rm /etc/systemd/system/ram-monitor.service

# Reload systemd
sudo systemctl daemon-reload
```

## Troubleshooting

### Monitor doesn't kill processes
- Ensure running as root: `sudo python3 ram_monitor.py`
- Check threshold is set correctly in the script
- Verify RAM is actually exceeding threshold: `free -h`

### Service won't start
```bash
# Check service status
sudo systemctl status ram-monitor.service

# Check logs for errors
sudo journalctl -u ram-monitor.service -n 50

# Verify Python path
which python3

# Verify psutil is installed
python3 -c "import psutil; print(psutil.__version__)"
```

### Permission denied errors
- Service must run as root to kill processes
- Check service file has `User=root`

## Security Considerations

- This service runs as root to kill processes
- Critical processes are protected by default
- Review `PROTECTED_PROCESSES` list in `ram_monitor.py`
- Logs all kills for auditing

## Performance Impact

- Minimal: Checks RAM every 2 seconds
- Uses ~10-20 MB RAM itself
- Negligible CPU usage (< 0.1%)

## License

MIT License - Use at your own risk
