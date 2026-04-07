import logging
from pathlib import Path


def setup_logging(logname: str):

    ROOT_DIR = Path(__file__).parents[2]
    LOGS_DIR = ROOT_DIR / "logs"
    LOGS_DIR.mkdir(exist_ok=True)

    log_path = LOGS_DIR / f"{logname}.log"

    # Logging settings
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(threadName)s - [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ],
        datefmt="%Y-%m-%d %H:%M:%S"
    )