import json
from confluent_kafka import Producer


class EnergyKafkaProducer:

    def __init__(self):
        self.producer = Producer({
        "bootstrap.servers": "127.0.0.1:9092",
        "client.id": "epias-producer"
        })

    def send_data(self, topic, items):

        for item in items:
            self.producer.produce(
                topic=topic,
                key=item["date"].encode("utf-8"),
                value=json.dumps(
                    item,
                    ensure_ascii=False
                ).encode("utf-8")
            )

            # Kafka mesajlarını işle
            self.producer.poll(0)

        # Mesajların gönderilmesini bekle
        remaining = self.producer.flush(30)

        if remaining:
            raise RuntimeError(
                f"{remaining} Kafka mesajı gönderilemedi."
            )

        print(
            f"{len(items)} mesaj Kafka'ya gönderildi: {topic}"
        )
