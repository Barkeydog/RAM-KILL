#!/home/distiller/projects/ram-stopper/.venv/bin/python3
"""
RAM Monitor - Prevents system crashes by killing processes when RAM exceeds threshold
Monitors total RAM usage and kills the most memory-intensive process when threshold is exceeded.
"""

import os
import sys
import time
import signal
import psutil
import logging
from datetime import datetime

# Configuration
RAM_THRESHOLD_GB = 7.5  # Kill processes when total RAM usage exceeds this
CHECK_INTERVAL_SECONDS = 2  # How often to check RAM usage
LOG_FILE = "/var/log/ram_monitor.log"
PROTECTED_PROCESSES = ["systemd", "init", "sshd", "ram_monitor.py"]

# Try to set up logging
try:
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
except PermissionError:
    # Fall back to console logging if we can't write to /var/log
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    LOG_FILE = None

logger = logging.getLogger(__name__)


def get_ram_usage_gb():
    """Get current RAM usage in GB"""
    mem = psutil.virtual_memory()
    return mem.used / (1024 ** 3)


def get_total_ram_gb():
    """Get total RAM in GB"""
    mem = psutil.virtual_memory()
    return mem.total / (1024 ** 3)


def is_protected_process(proc):
    """Check if a process should be protected from killing"""
    try:
        name = proc.name()
        cmdline = ' '.join(proc.cmdline())

        # Protect system-critical processes
        if name in PROTECTED_PROCESSES:
            return True

        # Protect this script itself
        if 'ram_monitor.py' in cmdline:
            return True

        # Protect root processes (extra safety)
        if proc.username() == 'root' and proc.pid < 1000:
            return True

        return False
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return True  # If we can't access it, don't kill it


def find_biggest_killable_process():
    """Find the process using the most RAM that we can safely kill"""
    processes = []

    for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cmdline', 'username']):
        try:
            if is_protected_process(proc):
                continue

            mem_mb = proc.info['memory_info'].rss / (1024 * 1024)
            processes.append({
                'pid': proc.info['pid'],
                'name': proc.info['name'],
                'memory_mb': mem_mb,
                'cmdline': ' '.join(proc.info['cmdline'][:3]) if proc.info['cmdline'] else proc.info['name']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    # Sort by memory usage
    processes.sort(key=lambda x: x['memory_mb'], reverse=True)

    return processes[0] if processes else None


def kill_process(proc_info):
    """Kill a process by PID"""
    pid = proc_info['pid']
    name = proc_info['name']
    mem_mb = proc_info['memory_mb']

    logger.warning(f"Killing process: PID={pid}, Name={name}, Memory={mem_mb:.1f}MB")
    logger.warning(f"Command: {proc_info['cmdline']}")

    try:
        os.kill(pid, signal.SIGTERM)
        time.sleep(1)

        # Check if process still exists
        try:
            os.kill(pid, 0)  # Check if process exists
            # Still alive, use SIGKILL
            logger.warning(f"Process {pid} didn't respond to SIGTERM, using SIGKILL")
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass  # Process is dead

        logger.info(f"Successfully killed process {pid} ({name})")
        return True

    except ProcessLookupError:
        logger.info(f"Process {pid} already terminated")
        return True
    except PermissionError:
        logger.error(f"Permission denied to kill process {pid}")
        return False
    except Exception as e:
        logger.error(f"Error killing process {pid}: {e}")
        return False


def monitor_ram():
    """Main monitoring loop"""
    total_ram = get_total_ram_gb()
    threshold_gb = RAM_THRESHOLD_GB

    logger.info(f"RAM Monitor started")
    logger.info(f"Total RAM: {total_ram:.2f} GB")
    logger.info(f"Threshold: {threshold_gb:.2f} GB ({(threshold_gb/total_ram)*100:.1f}%)")
    logger.info(f"Check interval: {CHECK_INTERVAL_SECONDS} seconds")

    print(f"RAM Monitor running...")
    print(f"Total RAM: {total_ram:.2f} GB")
    print(f"Threshold: {threshold_gb:.2f} GB")
    print(f"Monitoring interval: {CHECK_INTERVAL_SECONDS}s")
    if LOG_FILE:
        print(f"Logging to: {LOG_FILE}")

    while True:
        try:
            current_ram = get_ram_usage_gb()

            if current_ram >= threshold_gb:
                logger.warning(f"RAM threshold exceeded! Current: {current_ram:.2f} GB / {threshold_gb:.2f} GB")
                print(f"\n⚠️  RAM THRESHOLD EXCEEDED: {current_ram:.2f} GB / {threshold_gb:.2f} GB")

                # Find and kill the biggest process
                proc = find_biggest_killable_process()

                if proc:
                    print(f"Killing: {proc['name']} (PID {proc['pid']}) - {proc['memory_mb']:.1f} MB")
                    kill_process(proc)

                    # Wait a bit for memory to be freed
                    time.sleep(2)

                    # Check new RAM usage
                    new_ram = get_ram_usage_gb()
                    logger.info(f"RAM after kill: {new_ram:.2f} GB (freed {current_ram - new_ram:.2f} GB)")
                    print(f"RAM after kill: {new_ram:.2f} GB")
                else:
                    logger.error("No killable processes found!")
                    print("⚠️  No killable processes found!")

            # Sleep until next check
            time.sleep(CHECK_INTERVAL_SECONDS)

        except KeyboardInterrupt:
            logger.info("RAM Monitor stopped by user")
            print("\nRAM Monitor stopped")
            break
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
            time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    # Check if running as root (needed to kill processes)
    if os.geteuid() != 0:
        print("⚠️  Warning: Not running as root. May not be able to kill all processes.")
        print("   For full functionality, run with: sudo python3 ram_monitor.py")
        print()

    try:
        monitor_ram()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"Fatal error: {e}")
        sys.exit(1)
