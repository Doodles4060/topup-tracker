import subprocess, json, datetime
from db import DatabaseDriver
import utils

driver = DatabaseDriver()

print("Getting id of the last record from database")
last_record_id = driver.get_last_record_id()
print(f"\tLast record: {last_record_id}")

print("Fetching network events...")
data = utils.fetch_network_data(last_record_id)
print("All network events fetched successfully.")
print(f"\tFetched {len(data)} network events")

for record in data:
    record_id = int(record["RecordId"])
    event_datetime = record["TimeCreated"]
    event_id = int(record["Id"])
    message = record["Message"]

    log = driver.create_or_ignore_network_event(record_id, event_datetime, event_id, message)
    print(f"\t[{log["status"]}]: {log["message"]}")

print("Network events processed successfully.")

# Get monthly data
print()
monthly_data = driver.calculate_network_time_by_every_month()
# Print monthly data
print("\tMonth\t| Hours")
for month, hours in monthly_data.items():
    print(f"\t{month}\t| {hours}")

last_topup_date = datetime.datetime.strptime("2026-02-25 15:00:00", "%Y-%m-%d %H:%M:%S")
print("\n[TEST]: Last top-up date:", last_topup_date)

print("Calculating network time since the last top-up...")
hours = driver.calculate_network_time_since(last_topup_date.isoformat())
print(f"\tHours since the last top-up: {hours}h")

# Adding top-up
driver.create_topup(last_topup_date, 8.5)
