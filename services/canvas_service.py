import re

from models import Canvas, db


GRID_SIZE = 32
HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")


class CanvasValidationError(ValueError):
    pass


def validate_name(name):
    if not isinstance(name, str):
        raise CanvasValidationError("Canvas name is required.")

    normalized_name = name.strip()
    if not normalized_name:
        raise CanvasValidationError("Canvas name is required.")

    if len(normalized_name) > 255:
        raise CanvasValidationError("Canvas name must be 255 characters or fewer.")

    return normalized_name


def validate_pixel_data(pixel_data):
    if not isinstance(pixel_data, list) or len(pixel_data) != GRID_SIZE:
        raise CanvasValidationError("Pixel data must contain 32 rows.")

    normalized_grid = []
    for row in pixel_data:
        if not isinstance(row, list) or len(row) != GRID_SIZE:
            raise CanvasValidationError("Each pixel row must contain 32 colours.")

        normalized_row = []
        for color in row:
            if not isinstance(color, str) or not HEX_COLOR_PATTERN.fullmatch(color):
                raise CanvasValidationError("Each pixel must be a hex colour string.")

            normalized_row.append(color.upper())

        normalized_grid.append(normalized_row)

    return normalized_grid


def create_canvas(name, pixel_data):
    canvas = Canvas(
        name=validate_name(name),
        pixel_data=validate_pixel_data(pixel_data),
    )
    db.session.add(canvas)
    db.session.commit()
    return canvas


def list_canvases():
    return Canvas.query.order_by(Canvas.created_at.desc()).all()
