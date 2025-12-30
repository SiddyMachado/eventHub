import logging
from logging.handlers import RotatingFileHandler
import os

# Make sure logs directory exists
os.makedirs("logs", exist_ok=True)

# Create a rotating file handler
file_handler = RotatingFileHandler(
    "logs/app.log",        # log file path
    maxBytes=5*1024*1024,  # 5 MB per file
    backupCount=5           # keep 5 old log files
)

# Set format for log messages
formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
file_handler.setFormatter(formatter)

# Set the default logging level
file_handler.setLevel(logging.INFO)

# Create a logger for the app
logger = logging.getLogger("my_flask_app")
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)