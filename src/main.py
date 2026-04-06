import logging
import sqlite3
from pathlib import Path
from datetime import datetime
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
from graph import workgraph

# Directory setting
ROOT_DIR = Path(__file__).parents[1]
DOCS_DIR = ROOT_DIR / "docs"
CKPTDB_DIR = ROOT_DIR / "checkpoint_db"
CREATED_PROJECT_DIR = ROOT_DIR / "created_projects"
LOGS_DIR = ROOT_DIR / "logs"

DOCS_DIR.mkdir(exist_ok=True)
CKPTDB_DIR.mkdir(exist_ok=True)
CREATED_PROJECT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Logging setting
def setup_logging():

    # Logging settings
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(threadName)s - [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOGS_DIR / "auto_workflow.log"),
            logging.StreamHandler()
        ],
        datefmt="%Y-%m-%d %H:%M:%S"
    )


# Run
if __name__ == "__main__":

    setup_logging()

    # DB Connection
    db_path = CKPTDB_DIR / "checkpoint.db"
    conn = sqlite3.connect(db_path, check_same_thread=False)
    ckpt = SqliteSaver(conn)
    logging.info(f"Connected to checkpoint database at {db_path}.")

    # Graph Compile & memory ckpt setting
    app = workgraph.compile(checkpointer=ckpt)
    prj_time = datetime.now().strftime("%Y%M%d_%H%m%s")
    ckpt_config = {"configurable": {"thread_id": "Auto_Project_03"}}
    logging.info("Worflow graph was compiled.")

    # Visualization
    graph_png_path = DOCS_DIR / "workflow.png"
    try:
        with open(graph_png_path, "wb") as f:
            f.write(app.get_graph().draw_mermaid_png())
        logging.info(f"Workflow graph visualization saved at {graph_png_path}.")
    except Exception as e:
        logging.error("Failed to plot graph. This process will be ignored.")

    # Proposal to LLM
    proposal = input("어떤 프로젝트를 만들어볼까요?\n")
    proposal = {"proposal": proposal}
    app.invoke(proposal, config=ckpt_config)