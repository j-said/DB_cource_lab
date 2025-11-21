from flask import Flask
from controller.artist_controller import artist_bp
from controller.playlist_controller import playlist_bp
from controller.subscription_controller import subscriptions_bp

app = Flask(__name__)

app.register_blueprint(artist_bp)
app.register_blueprint(playlist_bp)
app.register_blueprint(subscriptions_bp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
