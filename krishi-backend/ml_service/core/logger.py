import logging

def get_logger(name: str):
    return logging.getLogger(name)

def setup_logger():
    """Setup logger for the application."""
    logger = logging.getLogger('krishi_ml_service')
    logger.setLevel(logging.INFO)

    # Create console handler
    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)

    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(handler)

    return logger
