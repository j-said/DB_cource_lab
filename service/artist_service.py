from dao.artist_dao import ArtistDAO
from domain.artist_dto import ArtistDTO


class ArtistService:
    def __init__(self):
        self.dao = ArtistDAO()

    def get_all(self):
        return [a.to_dict() for a in self.dao.get_all()]

    def get_by_id(self, artist_id):
        artist = self.dao.get_by_id(artist_id)
        return artist.to_dict() if artist else None

    def get_by_country(self, country_id):
        return [a.to_dict() for a in self.dao.get_by_country(country_id)]

    def create(self, data):
        artist = ArtistDTO(
            None, data["name"], data.get("country_id"), data.get("label_id")
        )
        self.dao.create(artist)

    def update(self, artist_id, data):
        self.dao.update(artist_id, data)

    def delete(self, artist_id):
        self.dao.delete(artist_id)
