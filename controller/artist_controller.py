from flask import Blueprint, request, jsonify, abort
from service.artist_service import ArtistService

artist_bp = Blueprint("artist", __name__)
service = ArtistService()


# CRUD [cite: 2, 4]
@artist_bp.route("/artists", methods=["GET"])
def get_artists():
    return jsonify(service.get_all())


@artist_bp.route("/artists/<int:artist_id>", methods=["GET"])
def get_artist(artist_id):
    artist = service.get_by_id(artist_id)
    return jsonify(artist) if artist else abort(404)


@artist_bp.route("/artists", methods=["POST"])
def create_artist():
    service.create(request.json)
    return jsonify({"message": "Created"}), 201


@artist_bp.route("/artists/<int:artist_id>", methods=["PUT"])
def update_artist(artist_id):
    service.update(artist_id, request.json)
    return jsonify({"message": "Updated"})


@artist_bp.route("/artists/<int:artist_id>", methods=["DELETE"])
def delete_artist(artist_id):
    service.delete(artist_id)
    return jsonify({"message": "Deleted"})


# M:1 Relation (Artists in Country) [cite: 5]
@artist_bp.route("/countries/<int:country_id>/artists", methods=["GET"])
def get_artists_by_country(country_id):
    return jsonify(service.get_by_country(country_id))
