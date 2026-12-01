"""Entry point: python app.py  ->  http://127.0.0.1:5000"""
from flask import Flask
import config
from backend import database
from backend.camera import CameraManager
from backend.routes import bp
from backend.statistics import Statistics


def create_app():
    app = Flask(__name__)
    database.init_db()
    stats = Statistics()
    app.config["stats"] = stats
    app.config["camera"] = CameraManager(stats)
    app.register_blueprint(bp)
    return app


if __name__ == "__main__":
    # debug/reloader is OFF on purpose: it would open the webcam twice.
    create_app().run(host=config.HOST, port=config.PORT, debug=False, threaded=True)
