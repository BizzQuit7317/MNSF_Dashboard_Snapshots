import ssh_class as sc
from datetime import datetime
import pytz
import pandas as pd

### This block gets the current day and current hour, it will use these for the query to get specific data
london_tz = pytz.timezone('Europe/London')
london_time = datetime.now(london_tz)
formatted_time = london_time.strftime("%H")
formatted_date = london_time.strftime("%Y-%m-%d")

if len(formatted_time) == 2:
    formatted_time = f"{formatted_time}-00"
elif len(formatted_time) == 1:
    formatted_time = f"0{formatted_time}-00"

#client = sc.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/dev/ssh_keys/Mongo_Server.pem") #Initiate the client object
client = sc.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/home/ubuntu/tran_test/main/Mongo_Server.pem") #Initiate the client object
client.connect() #Connect the client to the ssh

client.open_ssh_tunnel("localhost", 27017, 27018) #Open a tunnel to the mongo server 

client.create_mongo_client(27018, "Snapshots") #We connect to the tunnel port for mongo and use the database Snapshots

rewards = client.mongo_client.query([{"Time": formatted_time}, {"Date": formatted_date}], "rewards") #Collect the rewards table as a dataframe
rewards.to_csv("/home/ubuntu/downloads/Rewards.csv", index=False) #Then we use pandas to push the dataframe to a csv to be read

fba_1 = client.mongo_client.query([{"Time": formatted_time}, {"Date": formatted_date}], "fba") #Collect the first fireBlocks assets table
fba_1.to_csv("/home/ubuntu/downloads/FB_assets_0.csv", index=False) #Adding the first fb assets file to the downlaods

### Some long conveluded block to just minus 1 from the time string
formatted_time = str(int(formatted_time.split("-")[0]) - 1)
if len(formatted_time) == 2:
    formatted_time = f"{formatted_time}-00"
elif len(formatted_time) == 1:
    formatted_time = f"0{formatted_time}-00"

fba_2 = client.mongo_client.query([{"Time": formatted_time}, {"Date": formatted_date}], "fba") #Collect the second fireBlocks assets table, this should be an hour behind the time
fba_2.to_csv("/home/ubuntu/downloads/FB_assets_1.csv", index=False) #Adding the first fb assets file to the downlaods

client.close_all() #Ensure all connections are closed before ending the script
