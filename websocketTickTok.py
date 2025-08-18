import asyncio
import websockets
import ssl
import json

async def send_updates(websocket, path):
    counter = 0
    with open('messages.json', 'r') as file:
        messages = json.load(file)['messages']
    
    while True:
        await asyncio.sleep(1)
        while True:
            try:
                with open('messages.json', 'r') as file:
                    new_messages = json.load(file)['messages']
                break
            except:
                await asyncio.sleep(1)
        if new_messages != messages:
            try:
                differenceMessageList = new_messages[len(messages):]
                messages = new_messages
                for message in differenceMessageList:
                    await websocket.send(json.dumps(message))
                counter = 0
            except:
                try:
                    await websocket.send(json.dumps("Messages Deleted"))
                except:
                    print('Error Avoided ')
        counter += 1         
        if counter >=90:
            try:
                await websocket.send(json.dumps('Stopped'))
            except:
                print('Stop Sending Error Avoided')
            counter = 0  
        

ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(certfile='../../SSL/devgadbadr.com.crt', keyfile='../../SSL/devgadbadr.com_key.txt')

start_server = websockets.serve(send_updates, "0.0.0.0", 4000, ssl=ssl_context)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()