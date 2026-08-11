from pathlib import Path
import pandas as pd


# ---------------------------------------------------------
# 1. SET PROJECT PATHS
# ---------------------------------------------------------

# __file__ points to this Python script.
# .parent = scripts folder
# .parent.parent = project root folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Folder containing processed files
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Folder containing raw downloaded files
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Main ratings file created during the transform step
RATINGS_FILE = PROCESSED_DIR / "ratings.csv"

# Movie metadata file from the Netflix Prize dataset
MOVIE_FILE = RAW_DIR / "movie_titles.csv"


# ---------------------------------------------------------
# 2. MAKE SURE THE PROCESSED FOLDER EXISTS
# ---------------------------------------------------------

PROCESSED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ---------------------------------------------------------
# 3. LOAD RATINGS DATA
# ---------------------------------------------------------

print("Loading ratings data...")

ratings = pd.read_csv(
    RATINGS_FILE,
    parse_dates=["RatingDate"]
)

print(f"Ratings loaded: {len(ratings):,} rows")


# ---------------------------------------------------------
# 4. BUILD DIMDATE
# ---------------------------------------------------------

print("\nBuilding DimDate...")

# Find the earliest and latest rating dates
minimum_date = ratings["RatingDate"].min()
maximum_date = ratings["RatingDate"].max()

print(f"Date range: {minimum_date} to {maximum_date}")

# Create one row for every date between
# the minimum and maximum rating date
dim_date = pd.DataFrame({
    "Date": pd.date_range(
        start=minimum_date,
        end=maximum_date,
        freq="D"
    )
})


# Add useful date attributes for Power BI and DAX
dim_date["Year"] = dim_date["Date"].dt.year

dim_date["MonthNumber"] = dim_date["Date"].dt.month

dim_date["MonthName"] = dim_date["Date"].dt.month_name()

dim_date["Quarter"] = (
    "Q"
    + dim_date["Date"].dt.quarter.astype(str)
)

dim_date["Day"] = dim_date["Date"].dt.day

dim_date["DayOfWeekNumber"] = dim_date["Date"].dt.dayofweek + 1

dim_date["DayOfWeekName"] = dim_date["Date"].dt.day_name()


# Optional Year-Month column.
# Useful for charts in Power BI.
dim_date["YearMonth"] = (
    dim_date["Date"]
    .dt.to_period("M")
    .astype(str)
)


# Save the date dimension
dim_date.to_csv(
    PROCESSED_DIR / "DimDate.csv",
    index=False
)

print(f"DimDate created: {len(dim_date):,} rows")


# ---------------------------------------------------------
# 5. BUILD DIMCUSTOMER
# ---------------------------------------------------------

print("\nBuilding DimCustomer...")

# The Netflix Prize dataset does not include
# customer names, locations, age, etc.
#
# Therefore, the customer dimension initially
# contains only unique CustomerID values.

dim_customer = (
    ratings[["CustomerID"]]
    .drop_duplicates()
    .sort_values("CustomerID")
    .reset_index(drop=True)
)


# Save customer dimension
dim_customer.to_csv(
    PROCESSED_DIR / "DimCustomer.csv",
    index=False
)

print(
    f"DimCustomer created: "
    f"{len(dim_customer):,} customers"
)


# ---------------------------------------------------------
# 6. BUILD DIMMOVIE
# ---------------------------------------------------------

print("\nBuilding DimMovie...")


# We cannot use a normal pd.read_csv() here because
# movie titles can contain commas.
#
# Example:
#
# 72,2001,Love, Actually
#
# A normal CSV parser may interpret that as
# four columns instead of three.
#
# To solve this, we split each line only
# on the first TWO commas.

movie_rows = []


with open(
    MOVIE_FILE,
    "r",
    encoding="latin1"
) as file:

    for line in file:

        # Remove newline characters and extra whitespace
        line = line.strip()

        # Ignore completely empty lines
        if not line:
            continue

        # Split into exactly three pieces:
        #
        # MovieID
        # ReleaseYear
        # Everything remaining becomes MovieTitle
        movie_id, release_year, movie_title = line.split(",", 2)

        movie_rows.append({
            "MovieID": int(movie_id),
            "ReleaseYear": release_year,
            "MovieTitle": movie_title
        })


# Convert the Python list into a pandas DataFrame
dim_movie = pd.DataFrame(movie_rows)


# ---------------------------------------------------------
# 7. CLEAN MOVIE DATA
# ---------------------------------------------------------

# Convert ReleaseYear into a numeric column.
#
# errors="coerce" means invalid/missing values
# become NaN instead of causing the program to crash.
dim_movie["ReleaseYear"] = pd.to_numeric(
    dim_movie["ReleaseYear"],
    errors="coerce"
)


# Pandas Int64 allows integers AND missing values.
dim_movie["ReleaseYear"] = (
    dim_movie["ReleaseYear"]
    .astype("Int64")
)


# Remove spaces around movie titles
dim_movie["MovieTitle"] = (
    dim_movie["MovieTitle"]
    .str.strip()
)


# Each MovieID should appear only once.
dim_movie = (
    dim_movie
    .drop_duplicates(
        subset=["MovieID"]
    )
    .sort_values("MovieID")
    .reset_index(drop=True)
)


# ---------------------------------------------------------
# 8. VALIDATE MOVIE DATA
# ---------------------------------------------------------

# MovieID should be unique in a dimension table.
assert dim_movie["MovieID"].is_unique, (
    "Duplicate MovieID values found."
)

# Movie IDs should not be missing.
assert dim_movie["MovieID"].isnull().sum() == 0, (
    "Missing MovieID values found."
)


# ---------------------------------------------------------
# 9. SAVE DIMMOVIE
# ---------------------------------------------------------

dim_movie.to_csv(
    PROCESSED_DIR / "DimMovie.csv",
    index=False
)

print(
    f"DimMovie created: "
    f"{len(dim_movie):,} movies"
)


# ---------------------------------------------------------
# 10. OPTIONAL DATA QUALITY CHECKS
# ---------------------------------------------------------

print("\nRunning data quality checks...")


# Check that ratings have valid movie IDs
ratings_movie_ids = set(
    ratings["MovieID"].unique()
)

movie_dimension_ids = set(
    dim_movie["MovieID"].unique()
)

missing_movies = (
    ratings_movie_ids
    - movie_dimension_ids
)

if missing_movies:
    print(
        f"Warning: {len(missing_movies):,} "
        "MovieIDs exist in ratings but not DimMovie."
    )
else:
    print(
        "All rating MovieIDs exist in DimMovie."
    )


# Check customers
ratings_customer_ids = set(
    ratings["CustomerID"].unique()
)

customer_dimension_ids = set(
    dim_customer["CustomerID"].unique()
)

missing_customers = (
    ratings_customer_ids
    - customer_dimension_ids
)

if missing_customers:
    print(
        f"Warning: {len(missing_customers):,} "
        "customers are missing from DimCustomer."
    )
else:
    print(
        "All rating CustomerIDs exist in DimCustomer."
    )


# ---------------------------------------------------------
# 11. FINISHED
# ---------------------------------------------------------

print("\n----------------------------------")
print("Dimension build complete.")
print("----------------------------------")

print("\nFiles created:")

print(
    PROCESSED_DIR / "DimDate.csv"
)

print(
    PROCESSED_DIR / "DimCustomer.csv"
)

print(
    PROCESSED_DIR / "DimMovie.csv"
)