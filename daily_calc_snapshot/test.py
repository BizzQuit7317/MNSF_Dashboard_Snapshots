import sys
import subprocess
import pandas as pd
sys.path.append("/home/ubuntu/control")
import ssh_class as sc
from datetime import datetime
import pytz, toml

london_tz = pytz.timezone('Europe/London')
london_time = datetime.now(london_tz)
formatted_time = london_time.strftime("%H-00")
formatted_date = london_time.strftime("%Y-%m-%d")

print(f"Running at {formatted_time}")

Client = sc.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/home/ubuntu/tran_test/main/Mongo_Server.pem")
Client.connect()

Client.open_ssh_tunnel("localhost", 27017, 27018)
Client.create_mongo_client(27018, "Snapshots")

sys.path.append("/home/ubuntu/store_daily_monthly")

# Run the script and capture its output
result = subprocess.run(
    ["python3", "/home/ubuntu/store_daily_monthly/generate_table.py"],
    capture_output=True,
    text=True
)

table_text = result.stdout  # The printed output is now stored in `table_text`
data = table_text.split("MTD Staking Rewards:")[1].split("==========================================")
data_top = data[0]
data_bottom = data[1]

"""
Converting the top section into a format that can 
be merged with a db
"""
try:
    top_list = []
    for i in data_top.split("\n"):
        try:
            for j in i.split("||"):
                try:
                    top_list.append(j.split(":")[1].replace(",", "").replace(" ", ""))
                except:
                    top_list.append(j.replace(",", "").replace(" ", ""))
        except:
            pass
    print({"MTD Staking Rewards":top_list[0], "DAY Staking Rewards":top_list[1], "MTD Funding":top_list[2], "DAY Funding":top_list[3], "MTM MTD":top_list[4], "DAY MTM":top_list[5], "MTD Total":top_list[6], "Daily Total":top_list[7], "GAV MTD%":top_list[8], "Cost":top_list[9], "Management Fees Pro Rata":top_list[10], "Performance Fees":top_list[11], "NAV MTD%":top_list[12], "Time":formatted_time, "Date":formatted_date})
    #Client.mongo_client.insert_row_collection("Daily_Calculation", {"MTD Staking Rewards":top_list[0], "DAY Staking Rewards":top_list[1], "MTD Funding":top_list[2], "DAY Funding":top_list[3], "MTM MTD":top_list[4], "DAY MTM":top_list[5], "MTD Total":top_list[6], "Daily Total":top_list[7], "GAV MTD%":top_list[8], "Cost":top_list[9], "Management Fees Pro Rata":top_list[10], "Performance Fees":top_list[11], "NAV MTD%":top_list[12], "Time":formatted_time, "Date":formatted_date})
except Exception as e:
    print("Error with daily calculation: {e}")
print("Finished Daily Calculation")

"""
Convert the table from string back into a table format
so it can be pushed into the db
"""
try:
    for i in data_bottom.split("\n"):
        my_list = [item for item in i.split(' ') if item != '']
        if len(my_list) == 10:
            print({"Symbol":my_list[1], "Staking Rewards MTD":my_list[2], "Funding MTD":my_list[3], "MTD Total":my_list[4], "Staking Rewards Daily":my_list[5], "Funding Daily":my_list[6], "Daily Total":my_list[7], "Staked Value":my_list[8], "Carry Value":my_list[9], "Time":formatted_time, "Date":formatted_date})
            #Client.mongo_client.insert_row_collection("Daily_Calculation_Breakdown", {"Symbol":my_list[1], "Staking Rewards MTD":my_list[2], "Funding MTD":my_list[3], "MTD Total":my_list[4], "Staking Rewards Daily":my_list[5], "Funding Daily":my_list[6], "Daily Total":my_list[7], "Staked Value":my_list[8], "Carry Value":my_list[9], "Time":formatted_time, "Date":formatted_date})
except Exception as e:
    print("Error with daily calculation breakdown: {e}")
print("Finished Calculation Breakdown\n#######################################################\n")
