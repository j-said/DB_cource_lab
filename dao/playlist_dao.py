from db import get_db_connection
from domain.song_dto import SongDTO


class PlaylistDAO:
    def get_songs_by_playlist(self, playlist_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        # Реалізація вимоги M:M [cite: 6]
        sql = """
            SELECT s.* FROM songs s
            JOIN playlist_songs ps ON s.id = ps.song_id
            WHERE ps.playlist_id = %s
        """
        cursor.execute(sql, (playlist_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return [SongDTO(**row) for row in result]
