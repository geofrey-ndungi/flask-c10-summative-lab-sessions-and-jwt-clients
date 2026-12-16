from flask import Flask, jsonify, make_response, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    get_jwt_identity,
    jwt_required,
)
from flask_migrate import Migrate

from models import Note, User, db

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-key"

db.init_app(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)


# I am using @jwt_required decorator for some endpoints to check if the request has a valid
# jwt access token. so thats why i didnt use it in login and signup endpoints


@app.route("/", methods=["GET"])
def index():
    return make_response({"message": "Welcome to the Notes App"}, 200)


@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return make_response(
            {"error": "Username and password are required"}, 400
        )

    if User.query.filter_by(username=username).first():
        return make_response({"error": "Username already exists"}, 400)

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return make_response({"message": "User created successfully"}, 201)


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return make_response({"error": "Invalid credentials"}, 401)

    access_token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": access_token}), 200


@app.route("/me", methods=["GET"])
@jwt_required()
def check_session():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user:
        return make_response({"error": "User not found"}, 404)

    return make_response(user.to_dict(), 200)


@app.route("/notes", methods=["GET"])
@jwt_required()
def get_notes():
    user_id = int(get_jwt_identity())
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    pagination = Note.query.filter_by(user_id=user_id).paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )

    return make_response(
        {
            "notes": [note.to_dict() for note in pagination.items],
            "total": pagination.total,
            "pages": pagination.pages,
            "current_page": pagination.page,
        },
        200,
    )


@app.route("/notes", methods=["POST"])
@jwt_required()
def create_note():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    title = data.get("title")
    content = data.get("content")

    if not title or not content:
        return make_response({"error": "Title and content required"}, 400)

    note = Note(title=title, content=content, user_id=user_id)
    db.session.add(note)
    db.session.commit()

    return make_response(note.to_dict(), 201)


@app.route("/notes/<int:id>", methods=["GET"])
@jwt_required()
def get_note(id):
    user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=id, user_id=user_id).first()

    if not note:
        return make_response({"error": "Note not found"}, 404)

    return make_response(note.to_dict(), 200)


@app.route("/notes/<int:id>", methods=["PATCH"])
@jwt_required()
def update_note(id):
    user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=id, user_id=user_id).first()

    if not note:
        return make_response({"error": "Note not found"}, 404)

    data = request.get_json()
    if "title" in data:
        note.title = data["title"]
    if "content" in data:
        note.content = data["content"]

    db.session.commit()
    return make_response(note.to_dict(), 200)


@app.route("/notes/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_note(id):
    user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=id, user_id=user_id).first()

    if not note:
        return make_response({"error": "Note not found"}, 404)

    db.session.delete(note)
    db.session.commit()
    return make_response({"message": "Note deleted"}, 200)


if __name__ == "__main__":
    app.run(debug=True)
