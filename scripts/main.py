# ---------------------------------------------------------
# main.py
#
# Purpose:
# Run the complete Netflix ETL pipeline in the correct order.
#
# Pipeline:
#
# EXTRACT
#    ↓
# TRANSFORM
#    ↓
# BUILD DIMENSIONS
#    ↓
# LOAD / VALIDATE
# ---------------------------------------------------------


# Import the main functions from the other scripts.
#
# These imports assume the scripts are all inside
# the same scripts/ folder.
from extract import extract_netflix
from transform import transform_netflix
from build_dimensions import build_dimensions
from load import run_load_stage


# ---------------------------------------------------------
# MAIN PIPELINE FUNCTION
# ---------------------------------------------------------

def main():
    """
    Run the complete Netflix ETL pipeline.
    """

    print("=" * 50)
    print("NETFLIX DATA ANALYTICS ETL PIPELINE")
    print("=" * 50)


    # -----------------------------------------------------
    # STEP 1: EXTRACT
    # -----------------------------------------------------

    print("\nSTEP 1: EXTRACT")
    print("-" * 50)

    extract_netflix()


    # -----------------------------------------------------
    # STEP 2: TRANSFORM
    # -----------------------------------------------------

    print("\nSTEP 2: TRANSFORM")
    print("-" * 50)

    transform_netflix()


    # -----------------------------------------------------
    # STEP 3: BUILD DIMENSIONS
    # -----------------------------------------------------

    print("\nSTEP 3: BUILD DIMENSIONS")
    print("-" * 50)

    build_dimensions()


    # -----------------------------------------------------
    # STEP 4: LOAD / VALIDATE
    # -----------------------------------------------------

    print("\nSTEP 4: LOAD / VALIDATE")
    print("-" * 50)

    run_load_stage()


    # -----------------------------------------------------
    # PIPELINE COMPLETE
    # -----------------------------------------------------

    print("\n" + "=" * 50)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 50)

    print("\nYour processed data is ready for Power BI.")


# ---------------------------------------------------------
# RUN PIPELINE
# ---------------------------------------------------------

# This makes sure the pipeline only runs when
# main.py is executed directly.
#
# Example:
#
# python scripts/main.py

if __name__ == "__main__":
    main()