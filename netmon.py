#!/usr/bin/env python3

import subprocess
import sqlite3
import datetime
import os

DB_PATH = os.path.expanduser("/home/user/Documents/codes/netmon/netmon.db")

def run_speedtest():
    try:
        result = subprocess.run(['speedtest-cli', '--simple'], capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            return None

        lines = result.stdout.strip().split('\n')
        ping = float(lines[0].split()[1])
        download = float(lines[1].split()[1])
        upload = float(lines[2].split()[1])
        return (ping, download, upload)
    except Exception:
        return None

def log_to_db(ping, download, upload):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO speed_log (timestamp, ping, download, upload) VALUES (?, ?, ?, ?)',
                  (datetime.datetime.now().isoformat(), ping, download, upload))
        conn.commit()
        print("Data inserted successfully.")
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

def is_online():
    try:
        subprocess.check_call(['ping', '-c', '1', '-W', '2', '8.8.8.8'], stdout=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def run_recovery():
    subprocess.call(['bash', '-i', '-c', 'r'])  # Assuming "r" is in your .bashrc as an alias

if __name__ == "__main__":
    if is_online():
        result = run_speedtest()
        if result:
            log_to_db(*result)
    else:
        run_recovery()
