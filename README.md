# Snapshot_internal
This is code for the ssh tunnel between the MNSF_Dashboard Sever and the Mongo DB Server. It contains code to move data in either direction using a ssh tunnel

- On_Server_Path: ~/control


# Restarting
- The server runs on services and cron jobs so you can safley restart the server from the aws console displayed above
- After restarting the instance, ssh into the server
- This specific job runs on a timed cronjob so we only need to check if cron is running *if it is not running will need more adnvanced trouble shooting steps*
```
systemctl status cron
```
- You can try and start cron with
```
sudo systemctl start cron
```

# Install python packages
- This script uses python poetry and has a poetry .toml file in the code directory **myproject.toml**
- simply naviagte to the directory and ruin the below command
```
cd ~/control
poetry install
```

# Additional information 
This is a secondary approach, instead of directly taking a snapshot of the webpage, I can use the 2 ubuntu server, *mnsf_dashboard* and *mongoDB* and support a **ftp** connection between them, this way I can take direct snapshots from the backend of the webpage without having to rely on a windows machine.
The idea will be to host the script on *mnsf_dashboard* so it can initiate the transfer

files can be found on the *mnsf_dashbaord* server in location **~/control/**

if your having issues with the tunnel run it manually first 
```
ssh -i Mongo_Server.pem -L 27018:localhost:27017 ubuntu@18.169.147.67 -N -vvv

```

to fully make sure the tunnel itself is working run the file **test_port.py** you should see this output with no tunnel
```
Failed to connect to localhost:27018: [Errno 111] Connection refused
```
Then run the ssh command above and open a second terminal run the **test_port.py** file again while the tunnel is open you should see
```
Successfully connected to localhost:27018
```

This is show that the tunnel and connection itself is working and any issue with be with MongoDB reading the inputs

you may also need to navigate to the sshd_config and enable AllowTcpForwards

```
sudo vim /etc/ssh/sshd_config
```
then change
```
AllowTcpForwarding yes
GatewayPorts no
```

you will also need to enable MongoDB to listen to the forwarded port 
```

```

![image](https://github.com/ab7317/snapshot_rust/assets/137265095/4f7322ad-d8e0-43ff-8f73-4d2b35c474c3)
- This should help visualise how data is moving across the network
- All the scripts actually sit on the MNSF_Server but the mongo script through an ssh tunnel will run on the mongoDB server

- To get the snapshots hourly I'm using **cron** to schedule the time based running

## Setting up cron
- first check if crontab is enabled (it should be by default on ubuntu)
```
systemctl status cron
```
- edit the crontab file to add the
```
sudo crontab -e
```
- add the following line to the bottom of the file and it should be ready
```
0 16 * * * /usr/bin/python3 /home/ubuntu/control/transfer.py
```
- The line will start the transfer.py file with python3 starting at the 0th minute, initiating at the 16th hour, then running every hour until it is stopped

## reading files
From the db we want to read historic rewards and fb_assets the file read_db.py does that , and is set to a crontab job that will loop every hour on the 5 minute mark, this just gives us enoughtime to ensure all the snapshots have been taken

for reference this is the content of my *crontab -e*
```
# Edit this file to introduce tasks to be run by cron.
#
# Each task to run has to be defined through a single line
# indicating with different fields when the task will be run
# and what command to run for the task
#
# To define the time you can provide concrete values for
# minute (m), hour (h), day of month (dom), month (mon),
# and day of week (dow) or use '*' in these fields (for 'any').
#
# Notice that tasks will be started based on the cron's system
# daemon's notion of time and timezones.
#
# Output of the crontab jobs (including errors) is sent through
# email to the user the crontab file belongs to (unless redirected).
#
# For example, you can run a backup of all your user accounts
# at 5 a.m every week with:
# 0 5 * * 1 tar -zcf /var/backups/home.tgz /home/
#
# For more information see the manual pages of crontab(5) and cron(8)
#
# m h  dom mon dow   command
0 * * * * /usr/bin/python3 /home/ubuntu/control/transfer.py >> /home/ubuntu/logfile.log 2>&1
5 * * * * /usr/bin/python3 /home/ubuntu/control/read_db.py >> /home/ubuntu/logfile_read.log 2>&1
```
