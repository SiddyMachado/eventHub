from flask import Flask
from dotenv import load_dotenv
import os
from models import db
from routes.webhooks import webhooks
from routes.api import api
from flask_sqlalchemy import SQLAlchemy

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["WEBHOOK_API_KEY"] = os.getenv("WEBHOOK_API_KEY")

# Initialize DB
db.init_app(app)

# Register blueprints
app.register_blueprint(webhooks, url_prefix="/webhooks")
app.register_blueprint(api, url_prefix="/api")

# Optional: create tables if they don't exist
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
