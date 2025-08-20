import logging
from logging.handlers import TimedRotatingFileHandler
from configparser import ConfigParser
import os
from datetime import datetime
import pytz
import sys

# Initialize the ConfigParser
config = ConfigParser()
config.read("config/bot.conf")

# Default logging settings
log_dir = config.get("logging", "log_directory", fallback="logs")
os.makedirs(log_dir, exist_ok=True)

log_encoding = config.get("logging", "log_encoding", fallback="utf-8")
log_timezone = config.get("logging", "timezone", fallback="Etc/UTC")
tz = pytz.timezone(log_timezone)

def get_log_filename(log_type):
    """Generate a log filename based on log type, date, and rollover count."""
    date_str = datetime.now(tz).strftime("%Y%m%d")
    log_files = [f for f in os.listdir(log_dir) if f.startswith(f"{date_str}-{log_type}")]
    count = len(log_files) + 1
    return os.path.join(log_dir, f"{date_str}-{count:04d}-{log_type}.log")
    
### ADDED FOR TEST THE CONSOLE LOGGING IN SYS LOG
def setup_combined_logger():
    """Sets up a combined logger for console and file output."""
    try:
        # Ensure log directory exists
        if not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        log_path = get_log_filename("sys")

        # Get the root logger
        root_logger = logging.getLogger()

        # Avoid adding duplicate handlers
        if root_logger.hasHandlers():
            return

        # File handler
        file_handler = TimedRotatingFileHandler(
            filename=log_path,
            when="midnight",
            encoding=log_encoding,
            backupCount=7  # Keep 7 days of logs
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(fmt="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
        file_handler.setFormatter(file_formatter)

        # Redirect stdout and stderr to the file
        sys.stdout = open(log_path, "a", encoding=log_encoding)
        sys.stderr = sys.stdout

        # Stream handler
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.DEBUG)
        stream_formatter = logging.Formatter(fmt="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
        stream_handler.setFormatter(stream_formatter)

        # Add handlers to the root logger
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(stream_handler)

    except Exception as e:
        print(f"Failed to set up logging: {e}")
        sys.exit(1)  # Exit gracefully with a meaningful error


# class ConsoleAndFileFormatter(logging.Formatter):
#     """Formatter to replicate console output in log files."""
#     def format(self, record):
#         if hasattr(record, "raw_message") and record.raw_message:
#             return record.raw_message  # Use raw message for exact replication
#         return super().format(record)

class TimezoneFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        local_time = datetime.fromtimestamp(record.created, tz)
        return local_time.strftime(datefmt or "%Y-%m-%d %H:%M:%S %Z")

def setup_logger(log_type, level=logging.INFO):
    """Sets up a logger for a specific log type."""
    logger = logging.getLogger(log_type)
    logger.setLevel(level)

    # Prevent duplicate handlers
    if logger.hasHandlers():
        return logger

    # File handler with formatted logs
    log_path = get_log_filename(log_type)
    file_handler = TimedRotatingFileHandler(
        filename=log_path,
        when="midnight",
        encoding=log_encoding,
        backupCount=7  # Keep 7 days of logs
    )
    #file_formatter = ConsoleAndFileFormatter(fmt="%(message)s")
    file_formatter = logging.Formatter(fmt="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    print("من اینجام")
    #file_formatter = TimezoneFormatter(fmt="[%(asctime)s] - [%(levelname)s] - [%(message)s]")
    file_handler.setFormatter(file_formatter)

    # Stream handler for live console logs
    stream_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(fmt="%(asctime)s:%(levelname)s:%(name)s:%(message)s")  # Simplified for live logs
    #console_formatter = TimezoneFormatter(fmt="[%(asctime)s] - [%(levelname)s] - [%(message)s]")
    stream_handler.setFormatter(console_formatter)

    # Add handlers to the logger
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    # Disable propagation to the root logger : ADDED TO TEST IF DUPLICATE LOGGIN IS SOLVED
    logger.propagate = False

    return logger

# Initialize loggers
sys_logger = setup_logger("sys", logging.DEBUG)
msg_logger = setup_logger("msg", logging.INFO)
bll_logger = setup_logger("bll", logging.WARNING)

def log_sys_event(message):
    """Log a system-level event."""
    #sys_logger.info(message)
    extra = {"raw_message": message}
    sys_logger.info(message, extra=extra)

def log_msg_event(user_details, event, message):
    """
    Log a message-related event.
    :param user_details: A dictionary containing user details like first_name, last_name, username, and phone_number.
    :param event: Event type (e.g., 'Text', 'Voice').
    :param message: Message content.
    """
    user_info = (
        f"First Name: {user_details.get('first_name', 'N/A')}, "
        f"Last Name: {user_details.get('last_name', 'N/A')}, "
        f"Username: {user_details.get('username', 'N/A')}, "
        f"Phone: {user_details.get('phone_number', 'Hidden')}"
    )
    #msg_logger.info(f"[{event}] [{user_info}] {message}")
    raw_message = f"[{event}] [{user_info}] {message}"
    extra = {"raw_message": raw_message}
    msg_logger.info(raw_message, extra=extra)

# Set up the root logger to propagate logs from all sources
def configure_root_logger():
    """Configure the root logger to capture all logs."""
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Stream handler for root logs
    stream_handler = logging.StreamHandler()
    #root_formatter = logging.Formatter(fmt="%(asctime)s:%(levelname)s:%(name)s:%(message)s")
    root_formatter = TimezoneFormatter(fmt="[%(asctime)s] - [%(levelname)s] - [%(message)s]")
    stream_handler.setFormatter(root_formatter)

    # Avoid duplicate handlers
    if not root_logger.hasHandlers():
        root_logger.addHandler(stream_handler)

    # Suppress noisy third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)
    logging.getLogger("transformers").setLevel(logging.WARNING)