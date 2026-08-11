import kagglehub
import shutil
from pathlib import Path


# ---------------------------------------------------------
# 1. SET PROJECT PATHS
# ---------------------------------------------------------

# Location of the project root.
#
# Example:
#
# Test Project/
#     scripts/
#         extract.py
#
# .parent        -> scripts/
# .parent.parent -> Test Project/
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# Raw data will be stored here:
#
# Test Project/data/raw/
RAW_DIR = PROJECT_ROOT / "data" / "raw"


# ---------------------------------------------------------
# 2. EXTRACT FUNCTION
# ---------------------------------------------------------

def extract_netflix():
    """
    Download the Netflix Prize dataset from Kaggle
    and copy it into the project's data/raw folder.
    """

    print("----------------------------------")
    print("Netflix Data Extraction")
    print("----------------------------------")


    # -----------------------------------------------------
    # CREATE RAW DIRECTORY
    # -----------------------------------------------------

    # Create data/raw if it does not already exist.
    RAW_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    # -----------------------------------------------------
    # DOWNLOAD DATASET
    # -----------------------------------------------------

    print("\nDownloading Netflix Prize dataset...")

    # KaggleHub downloads the dataset to its local cache
    # and returns the path where it was downloaded.
    download_path = kagglehub.dataset_download(
        "netflix-inc/netflix-prize-data"
    )

    # Convert the returned string into a Path object.
    download_path = Path(download_path)

    print("\nKaggle download location:")
    print(download_path)


    # -----------------------------------------------------
    # COPY DATA INTO PROJECT
    # -----------------------------------------------------

    print("\nCopying dataset to data/raw...")

    shutil.copytree(
        download_path,
        RAW_DIR,

        # Allows copying into data/raw even when
        # the directory already exists.
        dirs_exist_ok=True
    )


    # -----------------------------------------------------
    # FINISHED
    # -----------------------------------------------------

    print("\nExtraction complete.")

    print("\nDataset location:")
    print(RAW_DIR)


# ---------------------------------------------------------
# 3. RUN SCRIPT DIRECTLY
# ---------------------------------------------------------

# This allows extract.py to work in TWO ways:
#
# 1. Directly:
#
#    python scripts/extract.py
#
# 2. Imported by main.py:
#
#    from extract import extract_netflix
#
#    extract_netflix()

if __name__ == "__main__":
    extract_netflix()