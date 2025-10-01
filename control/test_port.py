import paramiko
import pymongo
import socket

local_port = 27018

def test_local_port_forwarding():
        try:
            sock = socket.create_connection(("localhost", local_port), timeout=10)
            print(f"Successfully connected to localhost:{local_port}")
            sock.close()
            return True
        except socket.error as e:
            print(f"Failed to connect to localhost:{local_port}: {e}")
            return False
        
test_local_port_forwarding()
