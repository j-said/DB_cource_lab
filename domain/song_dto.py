from dataclasses import dataclass
from decimal import Decimal


@dataclass
class SongDTO:
    id: int
    title: str
    album_id: int
    duration: int
    price: Decimal

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "duration_sec": self.duration,
            "price": float(self.price) if self.price else 0.0,
        }
