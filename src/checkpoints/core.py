import sqlite3
import logging
from langgraph.checkpoint.sqlite import SqliteSaver


def setup_checkpoint(db_path: str) -> SqliteSaver:
    """체크포인트 데이터베이스 연결 및 체크포인트 세이버 설정을 위한 메서드."""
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