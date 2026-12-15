import sqlite3, hashlib
from datetime import datetime

def add_user(db):
    username = input("New username: ").strip()
    password = input("New password: ").strip()
    pw_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    with db:
        db.execute(
            "INSERT OR REPLACE INTO users (username, password_hash) VALUES (?, ?)",
            (username, pw_hash)
        )
    print(f"User '{username}' saved.")

def generate_report(db):
    summary = db.execute("""
        SELECT hostname, COUNT(*), ROUND(AVG(cpu), 2), MAX(cpu), ROUND(AVG(ram), 2), ROUND(AVG(disk), 2)
        FROM telemetry
        GROUP BY hostname
    """).fetchall()

    alerts = db.execute("""
        SELECT hostname, timestamp, risk_level, alert_details
        FROM telemetry
        WHERE risk_level != 'NORMAL'
        ORDER BY id DESC
    """).fetchall()

    lines = [
        "# Host Security & Telemetry Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "## 1. Host Resource Summary",
        "| Hostname | Samples | Avg CPU (%) | Peak CPU (%) | Avg RAM (%) | Avg Disk (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |"
    ]

    for r in summary:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")

    lines.extend([
        "\n## 2. Security Alerts",
        "| Timestamp | Hostname | Severity | Details |",
        "| :--- | :--- | :--- | :--- |"
    ])

    if alerts:
        for a in alerts:
            lines.append(f"| {a[1]} | {a[0]} | **{a[2]}** | {a[3]} |")
    else:
        lines.append("| - | - | NORMAL | No threshold violations recorded |")

    with open("report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Saved report.md")


if __name__ == "__main__":
    db = sqlite3.connect("database.db")
    while True:
        choice = input("\n[1] Add user  [2] Generate report  [3] Exit: ").strip()
        if choice == "1":
            add_user(db)
        elif choice == "2":
            generate_report(db)
        elif choice == "3":
            break