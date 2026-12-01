"""Flask routes: page, MJPEG stream and JSON API."""
from flask import Blueprint, Response, abort, current_app, jsonify, render_template, request
from backend import database
from backend.camera import list_cameras

bp = Blueprint("main", __name__)
DEFAULT_VOICE = {"enabled": True, "volume": 1.0, "voice": ""}


@bp.before_request
def local_only():
    """Only the local machine may use the app."""
    if request.remote_addr not in ("127.0.0.1", "::1"):
        abort(403)


def _cam():
    return current_app.config["camera"]


def _err(msg, code=400):
    return jsonify({"ok": False, "error": msg}), code


@bp.errorhandler(Exception)
def on_error(exc):
    code = getattr(exc, "code", 500)
    return _err(getattr(exc, "description", None) or "Internal server error.", code if isinstance(code, int) else 500)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/video_feed")
def video_feed():
    if not _cam().running:
        return _err("Camera is not running.", 409)
    return Response(_cam().frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


@bp.get("/api/cameras")
def cameras():
    if _cam().running:
        return jsonify({"cameras": [{"index": 0, "name": "Active camera"}]})
    return jsonify({"cameras": list_cameras()})


@bp.post("/api/camera/start")
def camera_start():
    data = request.get_json(silent=True) or {}
    index = data.get("index", 0)
    if not isinstance(index, int) or not 0 <= index <= 9:
        return _err("Invalid camera index.")
    ok, msg = _cam().start(index)
    return (jsonify({"ok": True, "message": msg}) if ok else _err(msg, 503))


@bp.post("/api/camera/stop")
def camera_stop():
    _, msg = _cam().stop()
    return jsonify({"ok": True, "message": msg})


@bp.get("/api/detection")
def detection():
    return jsonify(_cam().state())


@bp.get("/api/statistics")
def statistics():
    s = current_app.config["stats"].snapshot()
    st = _cam().state()
    s.update(current_count=st["total"], hands=st["hands"], fps=st["fps"])
    return jsonify(s)


@bp.get("/api/history")
def history():
    limit = request.args.get("limit", 50, type=int)
    return jsonify({"history": database.get_history(max(1, min(limit, 200)))})


@bp.post("/api/history/clear")
def history_clear():
    database.clear_history()
    return jsonify({"ok": True})


@bp.post("/api/statistics/reset")
def statistics_reset():
    current_app.config["stats"].reset()
    return jsonify({"ok": True})


@bp.get("/api/voice/settings")
def voice_get():
    return jsonify(database.get_setting("voice", DEFAULT_VOICE))


@bp.post("/api/voice/settings")
def voice_set():
    d = request.get_json(silent=True) or {}
    try:
        s = {"enabled": bool(d.get("enabled", True)),
             "volume": max(0.0, min(1.0, float(d.get("volume", 1.0)))),
             "voice": str(d.get("voice", ""))[:200]}
    except (TypeError, ValueError):
        return _err("Invalid voice settings.")
    database.set_setting("voice", s)
    return jsonify({"ok": True, **s})
