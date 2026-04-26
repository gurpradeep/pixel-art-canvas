from flask import Flask, jsonify, render_template, request

from models import db, default_pixel_grid
from services.canvas_service import CanvasValidationError, create_canvas, list_canvases

PALETTE = [
    "#FFFFFF",
    "#000000",
    "#FF6B6B",
    "#FFD166",
    "#06D6A0",
    "#118AB2",
    "#8338EC",
    "#FF9F1C",
]

def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pixel_art.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            initial_grid=default_pixel_grid(),
            palette=PALETTE,
        )

    @app.route("/gallery")
    def gallery():
        return render_template("gallery.html", canvases=list_canvases())

    @app.post("/canvases")
    def save_canvas():
        payload = request.get_json(silent=True) or {}

        try:
            canvas = create_canvas(
                name=payload.get("name"),
                pixel_data=payload.get("pixel_data"),
            )
        except CanvasValidationError as exc:
            return jsonify({"message": str(exc)}), 400

        return (
            jsonify(
                {
                    "id": canvas.id,
                    "message": f'Canvas "{canvas.name}" saved successfully.',
                }
            ),
            201,
        )

    return app


def init_db(flask_app):
    with flask_app.app_context():
        db.create_all()


app = create_app()
init_db(app)


if __name__ == "__main__":
    app.run(debug=True)
