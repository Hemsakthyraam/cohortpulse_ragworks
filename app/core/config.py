import os


def memory_file_path() -> str:
    """
    Location for persistent student memory.
    Defaults to a repo-local `data/` folder to keep code and data separate.
    """

    return os.getenv("COHORTPULSE_MEMORY_FILE", "data/memory_store.json")

