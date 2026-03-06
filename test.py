import urllib.request
import urllib.error
import json

url = 'http://127.0.0.1:8000/process-email'
data = json.dumps({
    "subject": "Test Subject",
    "body": "Test Body",
    "requester_email": "aryatrivedi0210@gmail.com",
    "requester_name": "Test User"
}).encode('utf-8')

req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req) as response:
        out = response.read().decode('utf-8')
except urllib.error.HTTPError as e:
    out = e.read().decode('utf-8')

with open('error.json', 'w', encoding='utf-8') as f:
    f.write(out)
