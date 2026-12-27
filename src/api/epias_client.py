import requests
from getpass import getpass
import os
from dotenv import load_dotenv

load_dotenv()


class EpiasClient:

    BASE_URL = (
        "https://seffaflik.epias.com.tr/electricity-service"
    )

    LOGIN_URL = (
        "https://giris.epias.com.tr/cas/v1/tickets"
    )

    def __init__(self):
        self.tgt = None
        self.session = requests.Session()

    def login(self):
        username = os.getenv("EPIAS_USERNAME")
        password = os.getenv("EPIAS_PASSWORD")

        if not username or not password:
            raise RuntimeError(
                "EPİAŞ giriş bilgileri .env dosyasında bulunamadı."
            )

        response = self.session.post(
            self.LOGIN_URL,
            data={
                "username": username,
                "password": password
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "text/plain"
            },
            timeout=30
        )

        if response.status_code != 201:
            raise RuntimeError(
                f"EPİAŞ giriş başarısız: HTTP {response.status_code}"
            )

        self.tgt = response.text.strip()
        print("EPİAŞ girişi başarılı.")

    def fetch_data(self, endpoint, start_date, end_date):

        if not self.tgt:
            raise RuntimeError("Önce login() çalıştırılmalı.")

        all_items = []
        page_number = 1
        page_size = 100

        while True:

            payload = {
                "startDate": start_date,
                "endDate": end_date,
                "page": {
                    "number": page_number,
                    "size": page_size
                }
            }

            response = self.session.post(
                f"{self.BASE_URL}{endpoint}",
                headers={
                    "TGT": self.tgt,
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                json=payload,
                timeout=30
            )

            response.raise_for_status()

            items = response.json().get("items", [])

            print(f"Sayfa {page_number}: {len(items)} kayıt")

            if not items:
                break

            all_items.extend(items)

            if len(items) < page_size:
                break

            page_number += 1

        return sorted(
            all_items,
            key=lambda item: item["date"]
        )

    def get_consumption(self, start_date, end_date):
        return self.fetch_data(
            "/v1/consumption/data/realtime-consumption",
            start_date,
            end_date
        )

    def get_generation(self, start_date, end_date):
        return self.fetch_data(
            "/v1/generation/data/realtime-generation",
            start_date,
            end_date
        )
    def get_ptf(self, start_date, end_date):
        return self.fetch_data(
            "/v1/markets/dam/data/mcp",
            start_date,
            end_date
        )