import os

from flask import Flask

from config import DEBUG, SECRET_KEY
from controllers.api_controller import api_bp
from database.db import init_database
from services.data_loader_service import DataLoaderService


def create_app() -> Flask:
    """Application factory for the KALASHALA REST API."""

    application = Flask(__name__)
    application.config["SECRET_KEY"] = SECRET_KEY
    application.config["DEBUG"] = DEBUG

    init_database()
    loaded = DataLoaderService().load_if_empty()
    if loaded:
        print(f"Loaded {loaded} college records from CSV into database.")

    application.register_blueprint(api_bp)

    return application


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=DEBUG)
