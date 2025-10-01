#!/usr/bin/python3
import ssh_class as sc
from datetime import datetime
import pytz, toml, time
import pandas as pd

london_tz = pytz.timezone('Europe/London')
london_time = datetime.now(london_tz)
formatted_time = london_time.strftime("%H-%M")
formatted_date = london_time.strftime("%Y-%m-%d")

print(formatted_time)

#Client = sc.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/dev/ssh_keys/Mongo_Server.pem")
Client = sc.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/home/ubuntu/tran_test/main/Mongo_Server.pem")
Client.connect()

Client.open_ssh_tunnel("localhost", 27017, 27018)
Client.create_mongo_client(27018, "Snapshots")

print("Connected to Mongo Client")

"""
#Snapshotting tmp.py
data_list = Client.mongo_client.read_file('/var/www/html/html/tmp.py', 'py', python_parent_dir="/var/www/html/html/")
for i in data_list:
    collection_name = list(i.keys())[0]
    try:
        for j in i[collection_name]:
            j['Time'] = formatted_time
            j['Date'] = formatted_date
            Client.mongo_client.insert_row_collection(collection_name, j)
    except Exception as e:
        print(f"Error saving tmp.py: {e}")
        pass

print("Passed tmp.py")

#Snapshotting total.py
data_list = Client.mongo_client.read_file('/var/www/html/html/total.py', 'py', python_parent_dir="/var/www/html/html/")
for i in data_list:
    try:
        if list(i.keys())[0][-1:] != "_":
            i['Time'] = formatted_time
            i['Date'] = formatted_date


            Client.mongo_client.insert_row_collection("total_balance", i)

        else:
            pass
    except Exception as e:
        print(f"Error saving total.py: {e}")
        pass

print("Passed total.py")

#We should also get the data for the funding page with fundStore
data_list = Client.mongo_client.read_file('/var/www/html/html/fundStore.py', 'py', python_parent_dir="/var/www/html/html/")
for i in data_list[-1]['fundingFormat']:
    try:
        i['Time'] = formatted_time
        i['Date'] = formatted_date
        
        Client.mongo_client.insert_row_collection("all_funding", i)

    except Exception as e:
        print(f"Error saving fundStore.py: {e}")
        pass

print("Passed fundStore")

data_dict = toml.load("/home/ubuntu/control/kraken_latest_rewards.toml")  #('/var/www/html/kraken_latest_rewards.toml')
#print(data_dict, " Also need to store this data somewhere in the db")
format_dict = {}
with open ("/home/ubuntu/control/kraken_latest_rewards.toml", 'w') as f:  #('/var/www/html/kraken_latest_rewards.toml', 'w') as f:
    f.write("# config.toml\n")
    for i in data_dict:
        format_dict[i] = data_dict[i]['Size']
        data_dict[i]['Size'] = 0
        f.write(f"['{i}']\nSize = {data_dict[i]['Size']}\n")
format_dict['Time'] = formatted_time
format_dict['Date'] = formatted_date

Client.mongo_client.insert_row_collection("kraken_rewards", format_dict)

#Snapshotting fb table
data = pd.read_csv("/var/www/html/speedBlocks_fb.csv").to_dict(orient='records')
for i in data:
    i['Time'] = formatted_time
    i['Date'] = formatted_date
    Client.mongo_client.insert_row_collection("speedBlocks_fb", i)
"""

#Snapshotting breakdown constructor table from daily calculation run with updated prices
"""
data = pd.read_csv("/home/ubuntu/store_daily_monthly/bd_const.csv").to_dict(orient='records')
for i in data:
    i['Time'] = formatted_time
    i['Date'] = formatted_date
    Client.mongo_client.insert_row_collection("breakdown_const_daily_calc", i)
"""
try:

    current_time = time.time()
    utc_dt = datetime.utcfromtimestamp(current_time).replace(tzinfo=pytz.utc)
    london_tz = pytz.timezone("Europe/London")
    london_dt = utc_dt.astimezone(london_tz)
    date_part = london_dt.strftime("%Y-%m-%d")
    ann_avg_calc_date = london_dt.strftime("%d/%m/%Y")
    time_part = london_dt.hour
    daily_time_part = time_part - 1  # Subtract one hour

    if time_part < 10:
            time_part = f"0{time_part}"

    bd_const = Client.mongo_client.query_direct({
    "$and": [
        { "Time": f"{time_part}-00" },
        { "Date": date_part }#{ "Date": date_part }
    ]
    }, "breakdown_constructor")

    def get_epoch_time():
        date_breakdown = str(datetime.date.today()).split("-")
        dt = datetime.datetime(int(date_breakdown[0]), int(date_breakdown[1]), int(date_breakdown[2]), int(utc_time_part), 00, 00, tzinfo=datetime.timezone.utc)
        epoch_ms = int(dt.timestamp() * 1000)
        return epoch_ms

    def breakdown_price(row):
        try:
            if row['Coin'] == "USDT" or row['Coin'] == "USD":
                return 1
            resp = get("https://api.binance.com/api/v3/klines", params={"symbol":f'{row["Coin"]}USDT', "interval":"1m", "startTime":get_epoch_time(), "endTime":get_epoch_time()+60000, "limit":1})
            return resp.json()[0][1]
        except Exception as e:
            return 0
    print(bd_const)
    bd_const['Price'] = bd_const.apply(breakdown_price, axis=1)
    bd_const['USDValue'] = bd_const['Price'].astype(float) * bd_const['QTY'].astype(float)

    bd_const.to_csv("/home/ubuntu/store_daily_monthly/bd_const.csv")

    #Snapshotting breakdown constructor table from daily calculation run with updated prices
    data = pd.read_csv("/home/ubuntu/store_daily_monthly/bd_const.csv").to_dict(orient='records')
    for i in data:
        i['Time'] = formatted_time
        i['Date'] = formatted_date
        Client.mongo_client.insert_row_collection("breakdown_const_daily_calc", i)
except Exception as e:
    print(f"Failed to save breakdown new prices.\nError: {e}")


Client.close_all()

print("Finished \n======================================================================================================================\n")
