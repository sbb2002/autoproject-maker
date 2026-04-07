import sqlite3
import logging
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver


def setup_checkpoint(ckpt_name: str) -> SqliteSaver:
    """체크포인트 데이터베이스 연결 및 체크포인트 세이버 설정을 위한 메서드."""
    
    ROOT_DIR = Path(__file__).parents[2]
    CKPTDB_DIR = ROOT_DIR / "checkpoint_db"
    CKPTDB_DIR.mkdir(exist_ok=True)
    
    db_path = CKPTDB_DIR / f"ckpt_{ckpt_name}.db"

    conn = sqlite3.connect(db_path, check_same_thread=False)
    ckpt = SqliteSaver(conn)

    logging.info(f"Connected to checkpoint database at {db_path}.")

    return ckpt

def configure_checkpoint(ckpt: SqliteSaver, thread_id: str):
    """체크포인트 세이버에 스레드 ID 등 필요한 설정을 적용하는 메서드."""
    ckpt_config = {
        "configurable": {"thread_id": thread_id}}
    
    logging.info("Checkpoint configuration applied.")
    
    return ckpt_config