./setup.ps1 -ErrorAction Stop
./audit_and_upgrade.ps1
python validate_and_report.py
