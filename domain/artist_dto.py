from dataclasses import dataclass


@dataclass
class ArtistDTO:
    id: int
    name: str
    country_id: int
    label_id: int

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "country_id": self.country_id,
            "label_id": self.label_id,
        }
