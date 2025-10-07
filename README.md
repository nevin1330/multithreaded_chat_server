# Multithreaded Chat Server
A multithreaded hashtag based messaging system with server and client components. Uses TCP protocol.

## How to use
Start the server:
python tchatsrv.py 8080

Start the client:
python tchatcli.py 127.0.0.1 8080 username

## Available ommands
- `subscribe <hashtag>` - Subscribe to hashtag (max of 5)
- `unsubscribe <hashtag>` - Unsubscribe from hashtag  
- `message <hashtag> <text>` - Send message (1-150 chars)
- `timeline` - View subscribed messages
- `exit` - Disconnect

## Example Usage
# Terminal 1
python tchatsrv.py 8080

# Terminal 2  
python tchatcli.py 127.0.0.1 8080 alice
>> subscribe #general
>> message #general Hello world!

# Terminal 3
python tchatcli.py 127.0.0.1 8080 bob  
>> subscribe #general
>> timeline
