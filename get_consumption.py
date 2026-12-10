import requests
from getpass import getpass
from datetime import datetime, timedelta

# TGT al
username = input("EPİAŞ kullanıcı adı: ")
password = getpass("EPİAŞ şifre: ")

login_response = requests.post(
    "https://giris.epias.com.tr/cas/v1/tickets",
    data={
        "username": username,
        "password": password
    },
    headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "text/plain"
    }
)

print("Login Status:", login_response.status_code)

if login_response.status_code != 201:
    print("TGT alınamadı")
    exit()

tgt = login_response.text

# Son 24 saat
end_date = datetime.now().strftime("%Y-%m-%dT%H:%M:%S+03:00")
start_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S+03:00")

payload = {
    "startDate": start_date,
    "endDate": end_date,
    "page": {
        "number": 1,
        "size": 20
    }
}

response = requests.post(
    "https://seffaflik.epias.com.tr/electricity-service/v1/consumption/data/realtime-consumption",
    headers={
        "TGT": tgt,
        "Content-Type": "application/json",
        "Accept": "application/json"
    },
    json=payload
)

print("Consumption Status:", response.status_code)
print(response.text[:1000])