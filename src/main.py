import logging

from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv

from graph import workgraph
from checkpoints import setup_checkpoint, configure_checkpoint
from visualizer import plot_graph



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

    # Directory & Project information
    ROOT_DIR = Path(__file__).parents[1]
    DOCS_DIR = ROOT_DIR / "docs"
    CKPTDB_DIR = ROOT_DIR / "checkpoint_db"
    CREATED_PROJECT_DIR = ROOT_DIR / "created_projects"
    LOGS_DIR = ROOT_DIR / "logs"

    DOCS_DIR.mkdir(exist_ok=True)
    CKPTDB_DIR.mkdir(exist_ok=True)
    CREATED_PROJECT_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)
    prj_time = datetime.now().strftime("%Y%m%d_%H%M%S")

    # DB Connection
    db_path = CKPTDB_DIR / "checkpoint.db"
    ckpt = setup_checkpoint(db_path)
    ckpt_config = configure_checkpoint(ckpt, thread_id=f"Auto_Project_{prj_time}")
    
    # App Initialization
    app = workgraph.app(config=ckpt_config)

    # Visualization
    plot_path = DOCS_DIR / "workflow.png"
    plot_graph(app, plot_path)

    # Proposal to LLM
    proposal = input("어떤 프로젝트를 만들어볼까요?\n")
    proposal = {"proposal": proposal}
    app.invoke(proposal, config=ckpt_config)