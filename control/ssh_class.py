import paramiko, pymongo, socket
from sshtunnel import SSHTunnelForwarder
import mongo_class as mc

class SSHClient:
    def __init__(self, host: str, port: int, username: str, password: str, private_key: str):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.private_key = private_key
        self.client = paramiko.SSHClient()
        self.timeout = 10
        self.sftp = None
        self.tunnel = None
        self.mongo_client = None

    def connect(self) -> bool:
        try:
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            private_key = paramiko.RSAKey.from_private_key_file(self.private_key)

            self.client.connect(hostname=self.host, port=self.port, username=self.username, pkey=private_key, timeout=self.timeout)
            print("Client connected")


            return True
        except Exception as e:
            print(f"{e}")
            return False
    
    def sftp_open(self) -> bool:
        try:
            self.sftp = self.client.open_sftp()
            print(f"SFTP opened succefully")

            return True
        except Exception as e:
            print(f"Error opening SFTP conenction: {e}")
            return False

    def sftp_get_list_server_files(self, server_file_path: str) -> list:
        if self.sftp != None:
            try:
                return self.sftp.listdir(server_file_path)
            except Exception as e:
                print(f"Error listting files: {e}")
                return []
        else:
            print("Need to sftp_open before checking files")
            return []
        
    def sftp_transfer_file(self, client_file_path: str, server_file_path: str) -> bool:
        ###
        #Be sure to add the file extension to the server path, not doing so will give an error; Failure
        ###

        if self.sftp != None:
            try:
                self.sftp.put(client_file_path, server_file_path, callback=None, confirm=True)
                print(f"Successfully transfered files from {client_file_path} - {server_file_path}")

                return True
            except Exception as e:
                print(f"Error writing SFTP files: {e}")
                return False
        else:
            print("Need to sftp_open before checking files")
            return False

    def open_ssh_tunnel(self, mongo_hostname: str, mongo_port: int, local_port: int) -> bool:
        try:
            self.tunnel = SSHTunnelForwarder( (self.host, self.port), ssh_username='ubuntu', ssh_pkey=self.private_key, remote_bind_address=('localhost', 27017), local_bind_address=('127.0.0.1', 27018))
            self.tunnel.start()
            print(f"Tunnel opened")
            
            return True
        except Exception as e:
            print(f"Error opening mongo tunnel: {e}")
            return False
        
    def create_mongo_client(self, local_port: int, db_name: str) -> bool:
        if self.tunnel != None:
            try:
                self.mongo_client = mc.MongoDBClient(hostname='127.0.0.1', port=local_port, db_name=db_name)
                print("Mongo client established")

                return True
            except Exception as e:
                print(f"error with mongod: {e}")
                return False
        else:
            print("Need to open SSH tunnel first")
            return False

        
    def close_all(self):
        try:
            self.client.close()
        except Exception as e:
            print(f"Error closing ssh client: {e}")
        try:
            self.tunnel.close()
        except Exception as e:
            print(f"Error closing mongo tunnel: {e}")
        try:
            self.sftp.close()
        except Exception as e:
            print(f"Error closing sftp connection: {e}")
