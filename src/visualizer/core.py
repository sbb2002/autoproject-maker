import logging

from anyio import Path
from pathlib import Path

def plot_graph(app, png_name):
    ROOT_DIR = Path(__file__).parents[2]
    DOCS_DIR = ROOT_DIR / "docs"
    DOCS_DIR.mkdir(exist_ok=True)

    png_path = DOCS_DIR / png_name

    try:
        with open(png_path, 'wb') as f:
            f.write(app.get_graph().draw_mermaid_png())
        logging.info(f"Workflow graph visualization saved at {png_path}.")
    except Exception as e:
        logging.error("Failed to plot graph. This process will be ignored.")

