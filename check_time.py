import time
from binance.client import Client

client = Client()
server_time = client.get_server_time()['serverTime']
local_time = int(time.time() * 1000)
diff = local_time - server_time
print(f"Local time:  {local_time}")
print(f"Server time: {server_time}")
print(f"Difference:  {diff} ms")

if diff > 1000 or diff < -1000:
    print("Time is out of sync by more than 1 second!")
