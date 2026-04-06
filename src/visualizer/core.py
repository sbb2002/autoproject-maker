import logging


def plot_graph(app, path):
    try:
        with open(path, 'wb') as f:
            f.write(app.get_graph().draw_mermaid_png())
        logging.info(f"Workflow graph visualization saved at {path}.")
    except Exception as e:
        logging.error("Failed to plot graph. This process will be ignored.")

