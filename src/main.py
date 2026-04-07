from pathlib import Path
from datetime import datetime

from graph import workgraph
from checkpoints import setup_checkpoint, configure_checkpoint
from visualizer import plot_graph
from logger import setup_logging


# Run
if __name__ == "__main__":

    # Directory & Project information
    prj_time = datetime.now()
    prj_time = prj_time.strftime("%Y%m%d_%H%M%S")

    # Logging setup
    setup_logging(prj_time)

    # DB Connection
    ckpt = setup_checkpoint(prj_time)
    ckpt_config = configure_checkpoint(ckpt, thread_id=f"Auto_Project_{prj_time}")
    
    # App Initialization
    app = workgraph.app(config=ckpt_config)

    # Visualization
    plot_graph(app, prj_time)

    # Proposal to LLM
    proposal = input("어떤 프로젝트를 만들어볼까요?\n")
    proposal = {"proposal": proposal}
    app.invoke(proposal, config=ckpt_config)