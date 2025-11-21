from db import get_db_connection
from domain.artist_dto import ArtistDTO


class ArtistDAO:
    def get_all(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM artists")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return [ArtistDTO(**row) for row in result]

    def get_by_id(self, artist_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM artists WHERE id = %s", (artist_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return ArtistDTO(**row) if row else None

    def get_by_country(self, country_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM artists WHERE country_id = %s", (country_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return [ArtistDTO(**row) for row in result]

    def create(self, artist: ArtistDTO):
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO artists (name, country_id, label_id) VALUES (%s, %s, %s)"
        cursor.execute(sql, (artist.name, artist.country_id, artist.label_id))
        conn.commit()
        cursor.close()
        conn.close()

    def update(self, artist_id, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = "UPDATE artists SET name=%s, country_id=%s, label_id=%s WHERE id=%s"
        cursor.execute(
            sql, (data["name"], data["country_id"], data["label_id"], artist_id)
        )
        conn.commit()
        cursor.close()
        conn.close()

    def delete(self, artist_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM artists WHERE id = %s", (artist_id,))
        conn.commit()
        cursor.close()
        conn.close()
