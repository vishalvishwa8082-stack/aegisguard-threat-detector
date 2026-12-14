import time, random

LOG_FILE = "../logs/sample_auth.log"

normal_logs = [
    "Dec 14 13:20:01 mint-hp sshd[1024]: Accepted publickey for vishal from 192.168.1.15 port 51234 ssh2",
    "Dec 14 13:20:05 mint-hp systemd[1]: Started Session 42 of user vishal.",
    "Dec 14 13:20:10 mint-hp CRON[1099]: pam_unix(cron:session): session opened for user root"
]

attack_logs = [
    "Dec 14 13:21:01 mint-hp sshd[2201]: Failed password for invalid user admin from 45.33.32.156 port 44120 ssh2",
    "Dec 14 13:21:01 mint-hp sshd[2202]: Failed password for root from 45.33.32.156 port 44122 ssh2",
    "Dec 14 13:21:02 mint-hp sshd[2203]: Invalid user ubuntu from 45.33.32.156 port 44125 ssh2"
]

print("[SIMULATOR] Writing logs... Press Ctrl+C to stop.")
with open(LOG_FILE, "a") as f:
    while True:
        for _ in range(5):
            f.write(random.choice(normal_logs) + "\n")
            f.flush()
            time.sleep(1.5)
        print("[SIMULATOR] 🔥 Launching simulated SSH brute-force burst!")
        for _ in range(15):
            f.write(random.choice(attack_logs) + "\n")
            f.flush()
            time.sleep(0.05)
