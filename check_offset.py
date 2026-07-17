import time
from binance.client import Client

client = Client()
server_time = client.get_server_time()['serverTime']
local_time = int(time.time() * 1000)
diff = server_time - local_time
print("diff:", diff)
if hasattr(client, 'timestamp_offset'):
    print("Has timestamp_offset!")
else:
    print("Does not have timestamp_offset!")
