from datetime import datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def default_pixel_grid():
    return [["#FFFFFF" for _ in range(32)] for _ in range(32)]


class Canvas(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    pixel_data = db.Column(db.JSON, nullable=False, default=default_pixel_grid)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
