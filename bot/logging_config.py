import logging
from pathlib import Path

def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Create distinct formatter for the file logs
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Setup persistent file handler without conflicting with CLI terminal output
    file_handler = logging.FileHandler(log_dir / "trading_bot.log")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Prevent duplicate attachments
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    root_logger.addHandler(file_handler)
    
    # Suppress verbose warnings from underneath 
    logging.getLogger("urllib3").setLevel(logging.WARNING)
