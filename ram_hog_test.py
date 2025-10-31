#!/home/distiller/projects/ram-stopper/.venv/bin/python3
"""
RAM Hog Test Program - Gradually consumes RAM to test the RAM monitor
This program intentionally consumes memory to trigger the RAM monitor.
"""

import sys
import time
import psutil


def get_ram_usage_gb():
    """Get current total RAM usage in GB"""
    mem = psutil.virtual_memory()
    return mem.used / (1024 ** 3)


def get_total_ram_gb():
    """Get total RAM in GB"""
    mem = psutil.virtual_memory()
    return mem.total / (1024 ** 3)


def consume_ram(target_gb=None, chunk_mb=100, delay_seconds=1):
    """
    Gradually consume RAM until killed or target is reached.

    Args:
        target_gb: Target RAM to consume in GB (None = consume until killed)
        chunk_mb: How much RAM to allocate per iteration in MB
        delay_seconds: Delay between allocations
    """
    total_ram = get_total_ram_gb()
    current_ram = get_ram_usage_gb()

    print(f"RAM Hog Test Program")
    print(f"=" * 50)
    print(f"Total system RAM: {total_ram:.2f} GB")
    print(f"Current RAM usage: {current_ram:.2f} GB")
    print(f"RAM Monitor threshold: 7.5 GB")

    if target_gb:
        print(f"Target: Consume {target_gb:.2f} GB")
    else:
        print(f"Target: Consume RAM until killed by monitor")

    print(f"Chunk size: {chunk_mb} MB every {delay_seconds}s")
    print(f"=" * 50)
    print()

    # List to hold allocated memory (prevents garbage collection)
    memory_chunks = []
    total_consumed_mb = 0

    iteration = 0
    try:
        while True:
            # Allocate a chunk of memory (list of bytes)
            # Each byte is approximately 1 byte in memory
            chunk = bytearray(chunk_mb * 1024 * 1024)

            # Fill it with data to ensure it's actually allocated
            # (Python might optimize empty allocations)
            for i in range(0, len(chunk), 1024):
                chunk[i] = i % 256

            memory_chunks.append(chunk)
            total_consumed_mb += chunk_mb
            iteration += 1

            # Get current system RAM usage
            current_ram = get_ram_usage_gb()
            process_ram_mb = sum(len(c) for c in memory_chunks) / (1024 * 1024)

            print(f"Iteration {iteration:3d} | "
                  f"System RAM: {current_ram:.2f} GB | "
                  f"This process: {process_ram_mb:.0f} MB | "
                  f"Chunks: {len(memory_chunks)}")

            # Check if we've exceeded the RAM monitor threshold
            if current_ram >= 7.5:
                print(f"\n⚠️  THRESHOLD EXCEEDED! {current_ram:.2f} GB >= 7.5 GB")
                print(f"⏳ Waiting to be killed by RAM monitor...")

            # Check if we've reached our target
            if target_gb and process_ram_mb / 1024 >= target_gb:
                print(f"\n✓ Target reached: {process_ram_mb / 1024:.2f} GB allocated")
                print(f"  Holding memory... (Ctrl+C to exit)")
                # Hold the memory
                while True:
                    time.sleep(10)

            time.sleep(delay_seconds)

    except KeyboardInterrupt:
        print(f"\n\nInterrupted by user")
        print(f"Total consumed: {total_consumed_mb / 1024:.2f} GB over {iteration} iterations")
    except MemoryError:
        print(f"\n\n❌ MemoryError: System ran out of memory!")
        print(f"Total consumed: {total_consumed_mb / 1024:.2f} GB over {iteration} iterations")
        print(f"RAM Monitor should have killed this process before this happened!")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")


def main():
    """Main entry point with command line argument support"""
    target_gb = None
    chunk_mb = 100
    delay = 1

    if len(sys.argv) > 1:
        try:
            target_gb = float(sys.argv[1])
            print(f"Target set to {target_gb} GB from command line")
        except ValueError:
            print(f"Invalid target: {sys.argv[1]}")
            print(f"Usage: {sys.argv[0]} [target_gb] [chunk_mb] [delay_seconds]")
            sys.exit(1)

    if len(sys.argv) > 2:
        try:
            chunk_mb = int(sys.argv[2])
        except ValueError:
            print(f"Invalid chunk size: {sys.argv[2]}")
            sys.exit(1)

    if len(sys.argv) > 3:
        try:
            delay = float(sys.argv[3])
        except ValueError:
            print(f"Invalid delay: {sys.argv[3]}")
            sys.exit(1)

    consume_ram(target_gb=target_gb, chunk_mb=chunk_mb, delay_seconds=delay)


if __name__ == "__main__":
    main()
