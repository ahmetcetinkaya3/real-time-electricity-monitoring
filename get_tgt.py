import requests

url = "https://giris.epias.com.tr/cas/v1/tickets"

username = input("EPİAŞ kullanıcı adı / e-posta: ")
password = input("EPİAŞ şifre: ")

payload = {
    "username": username,
    "password": password
}

headers = {
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "text/plain"
}

response = requests.post(
    url,
    data=payload,
    headers=headers
)

print("HTTP Status:", response.status_code)

if response.status_code == 201:
    print("TGT Alındı:")
    print(response.text)
else:
    print("Hata:")
    print(response.text)