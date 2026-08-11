from pathlib import Path
import pandas as pd


# ---------------------------------------------------------
# 1. SET PROJECT PATHS
# ---------------------------------------------------------

# This script is located in:
#
# Test Project/scripts/load.py
#
# .parent = scripts/
# .parent.parent = Test Project/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# Define the files that Power BI will eventually use.
FACT_FILE = PROCESSED_DIR / "FactRatings.csv"
RATINGS_FILE = PROCESSED_DIR / "ratings.csv"

MOVIE_FILE = PROCESSED_DIR / "DimMovie.csv"
CUSTOMER_FILE = PROCESSED_DIR / "DimCustomer.csv"
DATE_FILE = PROCESSED_DIR / "DimDate.csv"


# ---------------------------------------------------------
# 2. PREPARE FACTRATINGS
# ---------------------------------------------------------

def prepare_fact_table():
    """
    Make sure FactRatings.csv exists.

    If transform.py created ratings.csv instead,
    rename it to FactRatings.csv.
    """

    if FACT_FILE.exists():
        print("FactRatings.csv already exists.")
        return

    if RATINGS_FILE.exists():

        print(
            "Renaming ratings.csv "
            "to FactRatings.csv..."
        )

        RATINGS_FILE.rename(
            FACT_FILE
        )

        print("FactRatings.csv created.")

    else:
        raise FileNotFoundError(
            "Neither ratings.csv nor "
            "FactRatings.csv was found."
        )


# ---------------------------------------------------------
# 3. CHECK REQUIRED FILES
# ---------------------------------------------------------

def check_files():
    """
    Confirm that all required processed files exist.
    """

    required_files = [
        FACT_FILE,
        MOVIE_FILE,
        CUSTOMER_FILE,
        DATE_FILE
    ]

    print("\nChecking required files...")

    for file_path in required_files:

        if not file_path.exists():

            raise FileNotFoundError(
                f"Missing required file: {file_path}"
            )

        print(
            f"Found: {file_path.name}"
        )


# ---------------------------------------------------------
# 4. LOAD TABLES
# ---------------------------------------------------------

def load_tables():
    """
    Load the processed CSV files into pandas.

    This is mainly for validation before Power BI.
    """

    print("\nLoading processed tables...")

    fact_ratings = pd.read_csv(
        FACT_FILE,
        parse_dates=["RatingDate"]
    )

    dim_movie = pd.read_csv(
        MOVIE_FILE
    )

    dim_customer = pd.read_csv(
        CUSTOMER_FILE
    )

    dim_date = pd.read_csv(
        DATE_FILE,
        parse_dates=["Date"]
    )

    print("All tables loaded.")

    return (
        fact_ratings,
        dim_movie,
        dim_customer,
        dim_date
    )


# ---------------------------------------------------------
# 5. VALIDATE DIMENSION PRIMARY KEYS
# ---------------------------------------------------------

def validate_primary_keys(
    dim_movie,
    dim_customer,
    dim_date
):
    """
    Check that dimension keys are unique.

    In a star schema, each dimension should have
    one unique row per key.
    """

    print(
        "\nValidating dimension keys..."
    )

    # MovieID must be unique in DimMovie.
    assert dim_movie["MovieID"].is_unique, (
        "DimMovie contains duplicate MovieID values."
    )

    # CustomerID must be unique in DimCustomer.
    assert dim_customer["CustomerID"].is_unique, (
        "DimCustomer contains duplicate CustomerID values."
    )

    # Date must be unique in DimDate.
    assert dim_date["Date"].is_unique, (
        "DimDate contains duplicate Date values."
    )

    print(
        "Dimension primary keys are valid."
    )


# ---------------------------------------------------------
# 6. VALIDATE MISSING VALUES
# ---------------------------------------------------------

def validate_missing_values(
    fact_ratings,
    dim_movie,
    dim_customer,
    dim_date
):
    """
    Check critical columns for missing values.
    """

    print(
        "\nChecking critical columns "
        "for missing values..."
    )

    assert fact_ratings["MovieID"].notna().all(), (
        "FactRatings has missing MovieID values."
    )

    assert fact_ratings["CustomerID"].notna().all(), (
        "FactRatings has missing CustomerID values."
    )

    assert fact_ratings["Rating"].notna().all(), (
        "FactRatings has missing Rating values."
    )

    assert fact_ratings["RatingDate"].notna().all(), (
        "FactRatings has missing RatingDate values."
    )

    assert dim_movie["MovieID"].notna().all(), (
        "DimMovie has missing MovieID values."
    )

    assert dim_customer["CustomerID"].notna().all(), (
        "DimCustomer has missing CustomerID values."
    )

    assert dim_date["Date"].notna().all(), (
        "DimDate has missing Date values."
    )

    print(
        "Critical columns contain no "
        "missing values."
    )


# ---------------------------------------------------------
# 7. VALIDATE RATINGS
# ---------------------------------------------------------

def validate_ratings(fact_ratings):
    """
    Netflix Prize ratings should be between 1 and 5.
    """

    print("\nValidating ratings...")

    assert fact_ratings["Rating"].between(
        1,
        5
    ).all(), (
        "FactRatings contains invalid ratings."
    )

    print(
        "All ratings are between 1 and 5."
    )


# ---------------------------------------------------------
# 8. VALIDATE FACT-TO-DIMENSION RELATIONSHIPS
# ---------------------------------------------------------

def validate_relationships(
    fact_ratings,
    dim_movie,
    dim_customer,
    dim_date
):
    """
    Make sure every foreign key in FactRatings
    exists in the corresponding dimension.
    """

    print(
        "\nValidating star-schema relationships..."
    )


    # -----------------------------------------------------
    # Movie relationship
    # -----------------------------------------------------

    fact_movie_ids = set(
        fact_ratings["MovieID"].unique()
    )

    dim_movie_ids = set(
        dim_movie["MovieID"].unique()
    )

    missing_movies = (
        fact_movie_ids
        - dim_movie_ids
    )

    assert len(missing_movies) == 0, (
        f"{len(missing_movies)} MovieIDs in "
        "FactRatings are missing from DimMovie."
    )


    # -----------------------------------------------------
    # Customer relationship
    # -----------------------------------------------------

    fact_customer_ids = set(
        fact_ratings["CustomerID"].unique()
    )

    dim_customer_ids = set(
        dim_customer["CustomerID"].unique()
    )

    missing_customers = (
        fact_customer_ids
        - dim_customer_ids
    )

    assert len(missing_customers) == 0, (
        f"{len(missing_customers)} CustomerIDs in "
        "FactRatings are missing from DimCustomer."
    )


    # -----------------------------------------------------
    # Date relationship
    # -----------------------------------------------------

    fact_dates = set(
        fact_ratings[
            "RatingDate"
        ].dt.normalize()
    )

    dim_dates = set(
        dim_date[
            "Date"
        ].dt.normalize()
    )

    missing_dates = (
        fact_dates
        - dim_dates
    )

    assert len(missing_dates) == 0, (
        f"{len(missing_dates)} RatingDate values "
        "are missing from DimDate."
    )


    print(
        "All fact-to-dimension "
        "relationships are valid."
    )


# ---------------------------------------------------------
# 9. PRINT TABLE SUMMARY
# ---------------------------------------------------------

def print_summary(
    fact_ratings,
    dim_movie,
    dim_customer,
    dim_date
):
    """
    Print useful information about the final model.
    """

    print("\n----------------------------------")
    print("ETL LOAD SUMMARY")
    print("----------------------------------")

    print(
        f"FactRatings rows: "
        f"{len(fact_ratings):,}"
    )

    print(
        f"Movies: "
        f"{len(dim_movie):,}"
    )

    print(
        f"Customers: "
        f"{len(dim_customer):,}"
    )

    print(
        f"Dates: "
        f"{len(dim_date):,}"
    )

    print(
        f"\nAverage rating: "
        f"{fact_ratings['Rating'].mean():.2f}"
    )

    print(
        f"Minimum rating date: "
        f"{fact_ratings['RatingDate'].min().date()}"
    )

    print(
        f"Maximum rating date: "
        f"{fact_ratings['RatingDate'].max().date()}"
    )


# ---------------------------------------------------------
# 10. MAIN FUNCTION
# ---------------------------------------------------------

def main():
    """
    Run the final validation/load stage.
    """

    print("----------------------------------")
    print("Netflix ETL Load Stage")
    print("----------------------------------")

    # Make sure FactRatings.csv exists.
    prepare_fact_table()

    # Make sure all required files exist.
    check_files()

    # Load the final data model.
    (
        fact_ratings,
        dim_movie,
        dim_customer,
        dim_date
    ) = load_tables()

    # Run data-quality checks.
    validate_primary_keys(
        dim_movie,
        dim_customer,
        dim_date
    )

    validate_missing_values(
        fact_ratings,
        dim_movie,
        dim_customer,
        dim_date
    )

    validate_ratings(
        fact_ratings
    )

    validate_relationships(
        fact_ratings,
        dim_movie,
        dim_customer,
        dim_date
    )

    # Display final results.
    print_summary(
        fact_ratings,
        dim_movie,
        dim_customer,
        dim_date
    )

    print("\n----------------------------------")
    print("Load stage completed successfully.")
    print("Data is ready for Power BI.")
    print("----------------------------------")


# ---------------------------------------------------------
# 11. RUN SCRIPT
# ---------------------------------------------------------

if __name__ == "__main__":
    main()