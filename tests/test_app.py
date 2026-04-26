from app import create_app
from models import Canvas, db, default_pixel_grid


def make_test_grid(color="#ABCDEF"):
    return [[color for _ in range(32)] for _ in range(32)]


def create_test_app(tmp_path):
    database_path = tmp_path / "test_pixel_art.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path}",
        }
    )

    with app.app_context():
        db.drop_all()
        db.create_all()

    return app


def test_index_route_serves_editor(tmp_path):
    app = create_test_app(tmp_path)
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Draw a 32x32 canvas" in page
    assert "Save canvas" in page
    assert "View gallery" in page


def test_gallery_route_shows_saved_canvases(tmp_path):
    app = create_test_app(tmp_path)

    with app.app_context():
        db.session.add(
            Canvas(
                name="First Dawn",
                pixel_data=make_test_grid("#ABCDEF"),
            )
        )
        db.session.add(
            Canvas(
                name="Night Bloom",
                pixel_data=make_test_grid("#123456"),
            )
        )
        db.session.commit()

    client = app.test_client()
    response = client.get("/gallery")

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Canvas gallery" in page
    assert "First Dawn" in page
    assert "Night Bloom" in page
    assert "Back to drawing board" in page


def test_gallery_route_shows_empty_state(tmp_path):
    app = create_test_app(tmp_path)
    client = app.test_client()

    response = client.get("/gallery")

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "No saved canvases yet" in page
    assert "Open drawing board" in page


def test_save_canvas_persists_canvas(tmp_path):
    app = create_test_app(tmp_path)
    client = app.test_client()

    response = client.post(
        "/canvases",
        json={
            "name": "Northern Lights",
            "pixel_data": make_test_grid(),
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["message"] == 'Canvas "Northern Lights" saved successfully.'

    with app.app_context():
        saved_canvas = db.session.get(Canvas, payload["id"])
        assert saved_canvas is not None
        assert saved_canvas.name == "Northern Lights"
        assert saved_canvas.pixel_data == make_test_grid()


def test_save_canvas_rejects_blank_name(tmp_path):
    app = create_test_app(tmp_path)
    client = app.test_client()

    response = client.post(
        "/canvases",
        json={
            "name": "   ",
            "pixel_data": default_pixel_grid(),
        },
    )

    assert response.status_code == 400
    assert response.get_json()["message"] == "Canvas name is required."


def test_save_canvas_rejects_invalid_pixel_grid(tmp_path):
    app = create_test_app(tmp_path)
    client = app.test_client()

    invalid_grid = make_test_grid()
    invalid_grid[0][0] = "red"

    response = client.post(
        "/canvases",
        json={
            "name": "Broken Palette",
            "pixel_data": invalid_grid,
        },
    )

    assert response.status_code == 400
    assert response.get_json()["message"] == "Each pixel must be a hex colour string."
