import json
import subprocess
from typing import List, Dict


def fetch_network_data(last_record_id: int) -> List[Dict[str, str]]:
    cmd = [
        "powershell", "-Command",
        f"""
        Get-WinEvent -LogName 'Microsoft-Windows-NetworkProfile/Operational' |
        Where-Object {{ $_.Id -eq 10000 -or $_.Id -eq 10001 }} |
        Where-Object {{ $_.Message -like '*WLAN-SR*' }} |
        Where-Object {{ $_.RecordId -gt {last_record_id} }} |
        Select-Object RecordId, @{{Name='TimeCreated'; Expression={{$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')}}}}, Id, Message |
        ConvertTo-Json
        """
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        network_data = json.loads(result.stdout)
    except json.decoder.JSONDecodeError:
        network_data = []
    return network_data

