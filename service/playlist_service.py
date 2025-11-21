from dao.playlist_dao import PlaylistDAO


class PlaylistService:
    def __init__(self):
        self.dao = PlaylistDAO()

    def get_playlist_songs(self, playlist_id):
        return [s.to_dict() for s in self.dao.get_songs_by_playlist(playlist_id)]
