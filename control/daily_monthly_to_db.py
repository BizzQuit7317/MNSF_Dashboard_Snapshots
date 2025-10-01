import sys, time, datetime
sys.path.append("/var/www/html/html")
import total
sys.path.append("/home/ubuntu/tran_test/classes/")
import mongo_class, ssh_class

#### Setup the connectino to the ssh tunnel and mongo client
Client = ssh_class.SSHClient("18.169.147.67", 22, "ubuntu",  "", "/home/ubuntu/tran_test/main/Mongo_Server.pem")
Client.connect()

Client.open_ssh_tunnel("localhost", 27017, 27018)
Client.create_mongo_client(27018, "Snapshots")

current_time = time.time()
old_time = current_time - 86400
human_old_time = datetime.datetime.utcfromtimestamp(old_time)
date_part = human_old_time.date().strftime("%Y-%m-%d")
time_part = human_old_time.time().hour

if time_part < 10:
    time_part = f"0{time_part}"

query = Client.mongo_client.query_direct({"$and": [{"Time":f"{time_part}-00"}, { "Date": date_part }, {"over":{"$gt":0.0}}]}, "total_balance")

#print({"$and": [{"Time":f"{time_part}-00"}, { "Date": date_part }, {"over":{"$gt":0.0}}]})

query_gav = query.to_dict(orient='records')[0]['over']

#print("query: ", query_gav)
#print("current: ", total.over)

gav = total.over - query_gav

print(gav)

#print("query: ", query_gav)
#print("current: ", total.over)

#gav = {"gav":total.over - query_gav, "Time":time_part, "Date":date_part}

#Client.mongo_client.insert_row_collection("Daily_gav", gav)

