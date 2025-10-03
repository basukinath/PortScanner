#!/usr/bin/env python
from __future__ import print_function
"""Multithreaded port scanner.

Refactored to add optional CLI arguments for non-interactive usage and to
centralize path resolution logic. Backwards compatible with previous
interactive prompt behaviour.

Author: Basuki (Hacktoberfest 2025 contribution)
"""
import socket
import subprocess
import sys
from datetime import datetime
import json
import argparse
try:
    import __builtin__ as builtins
except ImportError:
    import builtins
from multi.scanner_thread import split_processing
try:
    # Local util for resolving paths (new shared helper)
    from utils.path_utils import get_absolute_path
except Exception:  # pragma: no cover - fallback for legacy environments
    import os
    def get_absolute_path(relative_path):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        split_path = relative_path.split("/")
        return os.path.join(base_dir, *split_path)

exc = getattr(builtins, "IOError", IOError)

# Clear the screen (best-effort; works on *nix). Silently ignore on Windows.
try:
    subprocess.call('clear', shell=True)
except Exception:
    pass

parser = argparse.ArgumentParser(description="Simple multithreaded port scanner")
parser.add_argument('-H', '--host', help='Remote host to scan (e.g. localhost)')
parser.add_argument('-l', '--low', type=int, help='Override low port (inclusive)')
parser.add_argument('-u', '--high', type=int, help='Override high port (exclusive)')
parser.add_argument('-t', '--threads', type=int, help='Override number of threads')
parser.add_argument('--no-banner', action='store_true', help='Suppress banner output')
args = parser.parse_args()

# Ask for input only if host not provided via CLI
if args.host:
    remoteServer = args.host
else:
    try:
        remoteServer = raw_input("Enter a remote host to scan: ")
    except NameError:
        remoteServer = input("Enter a remote host to scan: ")

try:
    remoteServerIP = socket.gethostbyname(remoteServer)
except socket.gaierror:
    print('Hostname could not be resolved. Exiting')
    sys.exit(1)

if not args.no_banner:
    print("-" * 60)
    print("Please wait, scanning remote host....", remoteServerIP)
    print("-" * 60)

# Check what time the scan started
t1 = datetime.now()

# Getting port range values from config.json
try:
    with open(get_absolute_path('../config.json')) as config_file:
        config = json.load(config_file)
    range_high = int(config['range']['high'])
    range_low = int(config['range']['low'])
    CONST_NUM_THREADS = int(config['thread']['count'])
except IOError:
    print("config.json file not found; using defaults 1-1024 with 8 threads")
    range_low, range_high, CONST_NUM_THREADS = 1, 1024, 8
except ValueError:
    print("Invalid values in config.json; using safe defaults 1-1024 with 8 threads")
    range_low, range_high, CONST_NUM_THREADS = 1, 1024, 8

# CLI overrides
if args.low is not None:
    range_low = args.low
if args.high is not None:
    range_high = args.high
if args.threads is not None and args.threads > 0:
    CONST_NUM_THREADS = args.threads

if range_low >= range_high:
    print('Error: low port must be < high port')
    sys.exit(2)

ports = list(range(range_low, range_high, 1))

def scan(ports, start_port, end_port):
    try:
        for port in range(start_port, end_port):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((remoteServerIP, port))
            if result == 0:
                print("Port {}:\t Open".format(port))
            sock.close()
    except KeyboardInterrupt:
        print("You pressed Ctrl+C")
        sys.exit()
    except socket.error:
        print("Couldn't connect to server")
        sys.exit()

# calling function from scanner_thread.py for multithreading
split_processing(ports, CONST_NUM_THREADS, scan, range_low, range_high)

# Checking the time again
t2 = datetime.now()
total = t2 - t1
print('Scanning Completed in: ', total)

