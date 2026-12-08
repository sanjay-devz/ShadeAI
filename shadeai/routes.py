"""Flask routes and JSON APIs for shadeAI."""

from __future__ import annotations

import functools
from typing import Any, Callable

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from shadeai.analyzer import analyze_skin_tone
from shadeai.db import (
    authenticate_user,
    claim_analysis_for_user,
    create_collection,
    create_user,
    delete_collection,
    delete_user_analyses,
    get_analysis_by_id,
    get_collections,
    get_saved_colours,
    get_saved_outfits,
    get_user_analyses,
    get_user_by_email,
    get_user_by_id,
    remove_saved_colour,
    remove_saved_outfit,
    save_analysis,
    save_colour,
    save_outfit,
    update_user_password,
    update_user_profile,
)
from shadeai.palettes import (
    OUTFIT_SUGGESTIONS,
    get_depth_note,
    get_outfits,
    get_palette_for_undertone,
)

bp = Blueprint("main", __name__)

OCCASION_CHOICES = ["Casual", "Formal", "Traditional Wear", "Everyday Styling"]


@bp.before_app_request
def load_logged_in_user() -> None:
    user_id = session.get("user_id")
    g.user = get_user_by_id(user_id) if user_id else None

    latest_analysis = None
    latest_id = session.get("latest_analysis_id")
    if latest_id:
        latest_analysis = get_analysis_by_id(int(latest_id))
    if latest_analysis is None and g.user is not None:
        history = get_user_analyses(g.user["id"], limit=1)
        latest_analysis = history[0] if history else None
        if latest_analysis:
            session["latest_analysis_id"] = latest_analysis["id"]
    g.latest_analysis = latest_analysis


def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(view)
    def wrapped_view(**kwargs: Any) -> Any:
        if g.user is None:
            flash("Please sign in to access your personal dashboard and saved collections.", "info")
            return redirect(url_for("main.login", next=request.path))
        return view(**kwargs)

    return wrapped_view


def _claim_guest_analysis(user_id: int) -> None:
    latest_id = session.get("latest_analysis_id")
    if latest_id:
        claim_analysis_for_user(int(latest_id), user_id)


@bp.route("/")
def home() -> str:
    return render_template("index.html")


@bp.route("/signup", methods=["GET", "POST"])
def signup() -> Any:
    if g.user is not None:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        next_url = request.form.get("next") or url_for("main.dashboard")

        error = None
        if not name:
            error = "Please enter your name."
        elif not email or "@" not in email:
            error = "Please enter a valid email address."
        elif len(password) < 6:
            error = "Please choose a password of at least 6 characters."
        elif get_user_by_email(email):
            error = "An account with this email already exists. Try signing in instead."

        if error:
            flash(error, "error")
            return render_template("signup.html", next_url=next_url, name=name, email=email), 400

        user = create_user(name, email, password)
        latest_id = session.get("latest_analysis_id")
        session.clear()
        session["user_id"] = user["id"]
        if latest_id:
            session["latest_analysis_id"] = latest_id
            _claim_guest_analysis(user["id"])
        flash(f"Welcome to shadeAI, {user['name']}.", "success")
        return redirect(next_url if next_url.startswith("/") else url_for("main.dashboard"))

    return render_template("signup.html", next_url=request.args.get("next", ""))


@bp.route("/login", methods=["GET", "POST"])
def login() -> Any:
    if g.user is not None:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        next_url = request.form.get("next") or url_for("main.dashboard")

        user = authenticate_user(email, password)
        if user is None:
            flash("Invalid email or password. Please try again.", "error")
            return render_template("login.html", next_url=next_url, email=email), 401

        latest_id = session.get("latest_analysis_id")
        session.clear()
        session["user_id"] = user["id"]
        if latest_id:
            session["latest_analysis_id"] = latest_id
            _claim_guest_analysis(user["id"])
        flash(f"Welcome back, {user['name']}.", "success")
        return redirect(next_url if next_url.startswith("/") else url_for("main.dashboard"))

    return render_template("login.html", next_url=request.args.get("next", ""))


@bp.route("/logout", methods=["POST", "GET"])
def logout() -> Any:
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.home"))


@bp.route("/dashboard")
@login_required
def dashboard() -> str:
    analyses = get_user_analyses(g.user["id"], limit=6)
    latest = analyses[0] if analyses else g.latest_analysis
    palette = get_palette_for_undertone(latest["undertone"]) if latest else get_palette_for_undertone("Warm")
    saved_colours = get_saved_colours(g.user["id"])
    saved_outfits = get_saved_outfits(g.user["id"])
    collections = get_collections(g.user["id"])
    recommended_outfits = get_outfits(undertone=latest["undertone"] if latest else None)[:3]

    return render_template(
        "dashboard.html",
        latest=latest,
        analyses=analyses,
        palette=palette,
        saved_colours=saved_colours,
        saved_outfits=saved_outfits,
        collections=collections,
        recommended_outfits=recommended_outfits,
    )


@bp.route("/analyze", methods=["GET", "POST"])
def analyze() -> Any:
    if request.method == "POST":
        file = request.files.get("photo")
        if not file or not file.filename:
            flash("Please choose a photo to analyse.", "error")
            return redirect(url_for("main.analyze"))

        image_bytes = file.read()
        if not image_bytes:
            flash("The uploaded file appears to be empty.", "error")
            return redirect(url_for("main.analyze"))

        try:
            result = analyze_skin_tone(image_bytes)
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("main.analyze"))

        user_id = g.user["id"] if g.user else None
        saved = save_analysis(user_id, result)
        session["latest_analysis_id"] = saved["id"]
        return redirect(url_for("main.results", analysis_id=saved["id"]))

    return render_template("analyze.html")


@bp.route("/results")
@bp.route("/results/<int:analysis_id>")
def results(analysis_id: int | None = None) -> Any:
    analysis = get_analysis_by_id(analysis_id) if analysis_id is not None else g.latest_analysis
    if analysis_id is not None and analysis is None:
        abort(404)

    if analysis is None:
        return render_template("results.html", analysis=None, palette=None, outfits=[], depth_note="")

    # Ownership guard: if an analysis belongs to another user, disallow viewing
    if analysis["user_id"] is not None:
        if g.user is None or g.user["id"] != analysis["user_id"]:
            if session.get("latest_analysis_id") != analysis["id"]:
                abort(403)

    palette = get_palette_for_undertone(analysis["undertone"])
    outfits = get_outfits(undertone=analysis["undertone"])
    depth_note = get_depth_note(analysis["depth_label"])
    saved_hexes = {c["hex_code"].upper() for c in get_saved_colours(g.user["id"])} if g.user else set()

    return render_template(
        "results.html",
        analysis=analysis,
        palette=palette,
        outfits=outfits,
        depth_note=depth_note,
        saved_hexes=saved_hexes,
    )


@bp.route("/palettes")
def palettes() -> str:
    default_undertone = g.latest_analysis["undertone"] if g.latest_analysis else "Warm"
    selected_undertone = request.args.get("undertone", default_undertone)
    if selected_undertone not in ("Warm", "Cool", "Neutral"):
        selected_undertone = default_undertone

    selected_category = request.args.get("category", "All")
    palette = get_palette_for_undertone(selected_undertone)

    colours = palette["colours"]
    if selected_category != "All":
        colours = [c for c in colours if c["category"].lower() == selected_category.lower()]

    saved_hexes = {c["hex_code"].upper() for c in get_saved_colours(g.user["id"])} if g.user else set()
    collections = get_collections(g.user["id"]) if g.user else []

    return render_template(
        "palettes.html",
        palette=palette,
        colours=colours,
        selected_undertone=palette["undertone"],
        selected_category=selected_category,
        saved_hexes=saved_hexes,
        collections=collections,
    )


@bp.route("/outfits")
def outfits() -> str:
    default_undertone = g.latest_analysis["undertone"] if g.latest_analysis else "All"
    selected_undertone = request.args.get("undertone", default_undertone)
    selected_occasion = request.args.get("occasion", "All")

    filtered = get_outfits(
        undertone=None if selected_undertone == "All" else selected_undertone,
        occasion=None if selected_occasion == "All" else selected_occasion,
    )
    saved_outfit_ids = {o["outfit_id"] for o in get_saved_outfits(g.user["id"])} if g.user else set()
    collections = get_collections(g.user["id"]) if g.user else []

    return render_template(
        "outfits.html",
        outfits=filtered,
        selected_undertone=selected_undertone,
        selected_occasion=selected_occasion,
        occasions=OCCASION_CHOICES,
        saved_outfit_ids=saved_outfit_ids,
        collections=collections,
    )


@bp.route("/collections")
@login_required
def collections() -> str:
    user_collections = get_collections(g.user["id"])
    saved_colours = get_saved_colours(g.user["id"])
    saved_outfits = get_saved_outfits(g.user["id"])
    active_collection = request.args.get("collection_id", "all")

    if active_collection != "all":
        try:
            cid = int(active_collection)
            saved_colours = [c for c in saved_colours if c["collection_id"] == cid]
            saved_outfits = [o for o in saved_outfits if o["collection_id"] == cid]
        except ValueError:
            active_collection = "all"

    return render_template(
        "collections.html",
        collections=user_collections,
        saved_colours=saved_colours,
        saved_outfits=saved_outfits,
        active_collection=active_collection,
    )


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile() -> Any:
    if request.method == "POST":
        action = request.form.get("action", "update_profile")

        if action == "update_profile":
            name = request.form.get("name", "").strip()
            occasions = request.form.getlist("occasions")
            privacy_mode = request.form.get("privacy_mode", "discard_photo")
            bio_note = request.form.get("bio_note", "")

            if not name:
                flash("Display name cannot be empty.", "error")
            else:
                g.user = update_user_profile(g.user["id"], name, occasions, privacy_mode, bio_note)
                flash("Profile preferences updated.", "success")

        elif action == "update_password":
            new_pw = request.form.get("new_password", "")
            if len(new_pw) < 6:
                flash("New password must be at least 6 characters.", "error")
            else:
                update_user_password(g.user["id"], new_pw)
                flash("Password updated.", "success")

        elif action == "clear_history":
            delete_user_analyses(g.user["id"])
            session.pop("latest_analysis_id", None)
            flash("Your saved analysis history has been cleared.", "info")

        return redirect(url_for("main.profile"))

    analyses_count = len(get_user_analyses(g.user["id"], limit=100))
    saved_colours_count = len(get_saved_colours(g.user["id"]))
    saved_outfits_count = len(get_saved_outfits(g.user["id"]))

    return render_template(
        "profile.html",
        occasions=OCCASION_CHOICES,
        analyses_count=analyses_count,
        saved_colours_count=saved_colours_count,
        saved_outfits_count=saved_outfits_count,
    )


# ---------------------------------------------------------------------------
# JSON APIs for seamless frontend interactions
# ---------------------------------------------------------------------------


@bp.route("/api/analyze", methods=["POST"])
def api_analyze() -> Any:
    file = request.files.get("photo")
    if not file or not file.filename:
        return jsonify({"ok": False, "error": "Please select an image file first."}), 400

    image_bytes = file.read()
    if not image_bytes:
        return jsonify({"ok": False, "error": "Uploaded file is empty."}), 400

    try:
        result = analyze_skin_tone(image_bytes)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

    user_id = g.user["id"] if g.user else None
    saved = save_analysis(user_id, result)
    session["latest_analysis_id"] = saved["id"]

    return jsonify(
        {
            "ok": True,
            "analysis_id": saved["id"],
            "redirect_url": url_for("main.results", analysis_id=saved["id"]),
            "result": saved,
        }
    )


@bp.route("/api/save-colour", methods=["POST"])
def api_save_colour() -> Any:
    if g.user is None:
        return jsonify({"ok": False, "auth_required": True, "login_url": url_for("main.login", next=request.referrer or "/palettes")}), 401

    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    hex_code = str(data.get("hex", "")).strip()
    if not name or not hex_code.startswith("#"):
        return jsonify({"ok": False, "error": "Valid colour name and HEX code are required."}), 400

    collection_id = data.get("collection_id")
    saved, created = save_colour(
        user_id=g.user["id"],
        colour_name=name,
        hex_code=hex_code,
        category=str(data.get("category", "Core")),
        undertone=str(data.get("undertone", "Neutral")),
        note=str(data.get("note", "")),
        collection_id=int(collection_id) if collection_id else None,
    )
    return jsonify({"ok": True, "created": created, "saved": saved})


@bp.route("/api/remove-colour/<int:saved_colour_id>", methods=["POST"])
def api_remove_colour(saved_colour_id: int) -> Any:
    if g.user is None:
        return jsonify({"ok": False, "auth_required": True}), 401
    removed = remove_saved_colour(g.user["id"], saved_colour_id)
    return jsonify({"ok": removed})


@bp.route("/api/save-outfit", methods=["POST"])
def api_save_outfit() -> Any:
    if g.user is None:
        return jsonify({"ok": False, "auth_required": True, "login_url": url_for("main.login", next="/outfits")}), 401

    data = request.get_json(silent=True) or {}
    outfit_id = str(data.get("outfit_id", "")).strip()
    match = next((o for o in OUTFIT_SUGGESTIONS if o["id"] == outfit_id), None)
    if match is None:
        return jsonify({"ok": False, "error": "Outfit suggestion not found."}), 404

    collection_id = data.get("collection_id")
    saved, created = save_outfit(
        user_id=g.user["id"],
        outfit=match,
        collection_id=int(collection_id) if collection_id else None,
    )
    return jsonify({"ok": True, "created": created, "saved": saved})


@bp.route("/api/remove-outfit/<int:saved_outfit_id>", methods=["POST"])
def api_remove_outfit(saved_outfit_id: int) -> Any:
    if g.user is None:
        return jsonify({"ok": False, "auth_required": True}), 401
    removed = remove_saved_outfit(g.user["id"], saved_outfit_id)
    return jsonify({"ok": removed})


@bp.route("/collections/create", methods=["POST"])
@login_required
def collections_create() -> Any:
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if not name:
        flash("Please give your collection a name.", "error")
    else:
        create_collection(g.user["id"], name, description)
        flash(f"Created collection '{name}'.", "success")
    return redirect(url_for("main.collections"))


@bp.route("/collections/<int:collection_id>/delete", methods=["POST"])
@login_required
def collections_delete(collection_id: int) -> Any:
    if delete_collection(g.user["id"], collection_id):
        flash("Collection deleted (saved items remain under 'All').", "info")
    return redirect(url_for("main.collections"))
