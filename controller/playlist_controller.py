from flask import Blueprint, jsonify
from service.playlist_service import PlaylistService

playlist_bp = Blueprint('playlist', __name__)
service = PlaylistService()

# M:M Relation (Songs in Playlist)
@playlist_bp.route('/playlists/<int:playlist_id>/songs', methods=['GET'])
def get_playlist_songs(playlist_id):
    return jsonify(service.get_playlist_songs(playlist_id))