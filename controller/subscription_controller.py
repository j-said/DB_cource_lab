from flask import Blueprint, request, jsonify
import mysql.connector
from db import get_db_connection

subscriptions_bp = Blueprint("subscriptions", __name__)


@subscriptions_bp.route("/subscriptions", methods=["GET"])
def get_subscriptions():
    try:
        conn = get_db_connection()
        # dictionary=True дозволяє отримати результат як словник {'id': 1, ...}
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM subscriptions")
        subscriptions = cursor.fetchall()

        cursor.close()
        conn.close()
        return jsonify(subscriptions), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/subscriptions", methods=["POST"])
def create_subscription():
    data = request.json
    # Очікує JSON: {"user_id": 1, "plan_type": "Premium", "price": 9.99}
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.callproc(
            "sp_create_subscription",
            [data["user_id"], data["plan_type"], data["price"]],
        )

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Subscription created"}), 201
    except mysql.connector.Error as err:
        # Тут спіймаємо помилку від тригера (наприклад, дублікат підписки)
        return jsonify({"error": str(err)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/admin/archive-subscriptions", methods=["POST"])
def archive_subscriptions():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.callproc("sp_archive_expired_subs")

        # Отримуємо повідомлення, яке повертає процедура (SELECT ... AS message)
        result_msg = "Archived"
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_msg = row[0]

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": result_msg}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/admin/generate-fake-subs", methods=["POST"])
def generate_fake_subs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.callproc("sp_batch_fake_subs")

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Fake subscriptions generated"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/subscriptions/<int:sub_id>/cancel", methods=["PUT"])
def cancel_subscription(sub_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE subscriptions SET status = 'Cancelled' WHERE id = %s", (sub_id,)
        )

        if cursor.rowcount == 0:
            return jsonify({"error": "Subscription not found"}), 404

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Subscription cancelled"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/users/follow-by-name", methods=["POST"])
def follow_artist_by_name():
    data = request.json
    # Очікує: {"username": "john_music", "artist_name": "The Weeknd"}
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.callproc(
            "sp_follow_artist_by_name", [data["username"], data["artist_name"]]
        )

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Followed successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/albums/<int:album_id>/financials", methods=["GET"])
def get_album_financials(album_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.callproc("sp_get_album_financials", [album_id])

        result = []
        for res in cursor.stored_results():
            result = res.fetchall()

        cursor.close()
        conn.close()
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@subscriptions_bp.route("/albums/<int:album_id>/stats", methods=["GET"])
def get_album_stats(album_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Викликає процедуру, яка всередині юзає FUNCTION f_get_album_price_sum
        cursor.callproc("sp_get_album_financials", [album_id])

        result = []
        for res in cursor.stored_results():
            result = res.fetchall()

        cursor.close()
        conn.close()
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
