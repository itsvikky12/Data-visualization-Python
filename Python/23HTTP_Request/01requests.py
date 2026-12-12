import requests

url = "https://www.google.com"

response = requests.get(url, timeout=10)
response.raise_for_status()

print(response.status_code)
