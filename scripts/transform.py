from pathlib import Path
import pandas as pd


# ---------------------------------------------------------
# 1. SET PROJECT PATHS
# ---------------------------------------------------------

# __file__ is the location of this script.
#
# Example:
# C:\Users\...\Test Project\scripts\transform.py
#
# .parent       = scripts/
# .parent.parent = Test Project/
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# Folder containing the raw Netflix files
RAW_DIR = PROJECT_ROOT / "data" / "raw"


# Folder where transformed files will be saved
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# Raw Netflix ratings file we want to transform.
#
# For now, we are only processing combined_data_1.txt.
# Later, we can modify the pipeline to process all four files.
RAW_FILE = RAW_DIR / "combined_data_1.txt"


# Final transformed ratings file
OUTPUT_FILE = PROCESSED_DIR / "ratings.csv"


# ---------------------------------------------------------
# 2. CREATE PROCESSED DIRECTORY
# ---------------------------------------------------------

# Create data/processed if it does not already exist.
#
# parents=True:
# Creates any missing parent directories.
#
# exist_ok=True:
# Does not raise an error if the folder already exists.
PROCESSED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ---------------------------------------------------------
# 3. SET CHUNK SIZE
# ---------------------------------------------------------

# The Netflix dataset is large.
#
# Instead of loading millions of rows into memory,
# we process 100,000 ratings at a time.
#
# Workflow:
#
# Raw file
#    ↓
# Read 100,000 ratings
#    ↓
# Create DataFrame
#    ↓
# Clean + validate
#    ↓
# Write to ratings.csv
#    ↓
# Clear memory
#    ↓
# Repeat
CHUNK_SIZE = 100_000


# ---------------------------------------------------------
# 4. FUNCTION TO PROCESS AND SAVE ONE CHUNK
# ---------------------------------------------------------

def save_chunk(rows, output_file, first_chunk):
    """
    Transform and save one chunk of Netflix rating records.

    Parameters
    ----------
    rows:
        List containing the rating records collected
        from the raw Netflix file.

    output_file:
        Location where the transformed CSV will be saved.

    first_chunk:
        True if this is the first chunk.
        False for all later chunks.

        This controls whether we create a new file or
        append to the existing file.
    """

    # -----------------------------------------------------
    # Convert list of rows into a pandas DataFrame
    # -----------------------------------------------------

    df = pd.DataFrame(
        rows,
        columns=[
            "MovieID",
            "CustomerID",
            "Rating",
            "RatingDate"
        ]
    )


    # -----------------------------------------------------
    # Convert RatingDate to a real datetime type
    # -----------------------------------------------------

    # Raw Netflix dates look like:
    #
    # 2005-09-06
    #
    # Pandas initially sees them as strings.
    # Converting them to datetime makes date analysis
    # much easier later in Power BI.
    df["RatingDate"] = pd.to_datetime(
        df["RatingDate"],
        errors="coerce"
    )


    # -----------------------------------------------------
    # Remove duplicate records
    # -----------------------------------------------------

    # drop_duplicates() removes rows that are
    # completely identical.
    df = df.drop_duplicates()


    # -----------------------------------------------------
    # DATA QUALITY CHECK: MovieID
    # -----------------------------------------------------

    # Every rating must belong to a movie.
    assert df["MovieID"].notna().all(), (
        "Missing MovieID detected."
    )


    # -----------------------------------------------------
    # DATA QUALITY CHECK: CustomerID
    # -----------------------------------------------------

    # Every rating must belong to a customer.
    assert df["CustomerID"].notna().all(), (
        "Missing CustomerID detected."
    )


    # -----------------------------------------------------
    # DATA QUALITY CHECK: Rating
    # -----------------------------------------------------

    # Netflix Prize ratings should only be:
    #
    # 1
    # 2
    # 3
    # 4
    # 5
    #
    # If something outside this range appears,
    # something is wrong with the source or parser.
    assert df["Rating"].between(1, 5).all(), (
        "Invalid rating detected."
    )


    # -----------------------------------------------------
    # DATA QUALITY CHECK: RatingDate
    # -----------------------------------------------------

    # Because we used:
    #
    # errors="coerce"
    #
    # invalid dates would become NaT.
    #
    # This assertion catches those invalid dates.
    assert df["RatingDate"].notna().all(), (
        "Invalid RatingDate detected."
    )


    # -----------------------------------------------------
    # WRITE CHUNK TO OUTPUT CSV
    # -----------------------------------------------------

    # For the first chunk:
    #
    # mode="w"
    #
    # means create/overwrite ratings.csv.
    #
    # For later chunks:
    #
    # mode="a"
    #
    # means append new records to ratings.csv.
    write_mode = "w" if first_chunk else "a"


    # Only write the column names for the first chunk.
    #
    # Otherwise every 100,000 rows would contain another:
    #
    # MovieID,CustomerID,Rating,RatingDate
    write_header = first_chunk


    df.to_csv(
        output_file,
        mode=write_mode,
        header=write_header,
        index=False
    )


# ---------------------------------------------------------
# 5. MAIN TRANSFORMATION FUNCTION
# ---------------------------------------------------------

def transform_netflix():
    """
    Read the raw Netflix Prize ratings file,
    transform it in chunks, and create ratings.csv.
    """

    print("----------------------------------")
    print("Netflix Ratings Transformation")
    print("----------------------------------")

    print(f"\nInput file:")
    print(RAW_FILE)

    print(f"\nOutput file:")
    print(OUTPUT_FILE)

    print(f"\nChunk size: {CHUNK_SIZE:,}")


    # -----------------------------------------------------
    # CHECK THAT RAW FILE EXISTS
    # -----------------------------------------------------

    # This provides a clearer error than waiting for
    # open() to fail later.
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw Netflix file not found: {RAW_FILE}"
        )


    # -----------------------------------------------------
    # VARIABLES USED WHILE READING
    # -----------------------------------------------------

    # Temporarily stores the current chunk.
    #
    # Importantly, this list does NOT store the
    # entire Netflix dataset.
    rows = []


    # Netflix stores the MovieID on its own line.
    #
    # Example:
    #
    # 1:
    #
    # followed by ratings:
    #
    # 1488844,3,2005-09-06
    # 822109,5,2005-05-13
    #
    # current_movie_id remembers which movie
    # the following ratings belong to.
    current_movie_id = None


    # Used to determine whether to create
    # or append to ratings.csv.
    first_chunk = True


    # Tracks how many rating rows have been processed.
    total_rows = 0


    # -----------------------------------------------------
    # 6. OPEN RAW NETFLIX FILE
    # -----------------------------------------------------

    # We read the file line-by-line instead of loading
    # the entire file into memory.
    with open(
        RAW_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        # -------------------------------------------------
        # 7. READ EACH LINE
        # -------------------------------------------------

        for line in file:

            # Remove newline characters and whitespace.
            line = line.strip()


            # Ignore empty lines if any exist.
            if not line:
                continue


            # -------------------------------------------------
            # 8. DETECT MOVIE ID
            # -------------------------------------------------

            # Movie lines look like:
            #
            # 1:
            # 2:
            # 3:
            #
            # Rating lines do not end in ":".
            if line.endswith(":"):

                # Remove ":" and convert the ID to integer.
                current_movie_id = int(
                    line.replace(":", "")
                )

                # Continue to the next line because
                # the MovieID line itself is not a rating.
                continue


            # -------------------------------------------------
            # 9. PARSE RATING RECORD
            # -------------------------------------------------

            # Rating rows look like:
            #
            # CustomerID,Rating,Date
            #
            # Example:
            #
            # 1488844,3,2005-09-06
            customer_id, rating, rating_date = (
                line.split(",")
            )


            # Store the rating temporarily.
            #
            # current_movie_id came from the most recent
            # MovieID line.
            rows.append([
                current_movie_id,
                int(customer_id),
                int(rating),
                rating_date
            ])


            # -------------------------------------------------
            # 10. CHECK IF CHUNK IS FULL
            # -------------------------------------------------

            if len(rows) >= CHUNK_SIZE:

                # Clean, validate and save the chunk.
                save_chunk(
                    rows,
                    OUTPUT_FILE,
                    first_chunk
                )


                # Update processed row count.
                total_rows += len(rows)


                # Display progress in the terminal.
                print(
                    f"Processed {total_rows:,} rows"
                )


                # -------------------------------------------------
                # 11. CLEAR MEMORY
                # -------------------------------------------------

                # The chunk has already been written to disk,
                # so we no longer need these rows.
                #
                # This is the key reason this approach uses
                # less memory than loading everything at once.
                rows.clear()


                # All future chunks should append rather
                # than overwrite ratings.csv.
                first_chunk = False


        # -----------------------------------------------------
        # 12. SAVE FINAL PARTIAL CHUNK
        # -----------------------------------------------------

        # The final chunk may contain fewer than
        # 100,000 records.
        #
        # Example:
        #
        # Chunk 1 = 100,000
        # Chunk 2 = 100,000
        # Final   = 42,731
        #
        # This makes sure those final records are not lost.
        if rows:

            save_chunk(
                rows,
                OUTPUT_FILE,
                first_chunk
            )

            total_rows += len(rows)

            print(
                f"Processed {total_rows:,} rows"
            )


    # ---------------------------------------------------------
    # 13. FINISHED
    # ---------------------------------------------------------

    print("\n----------------------------------")
    print("Transformation complete.")
    print("----------------------------------")

    print(
        f"Total ratings processed: "
        f"{total_rows:,}"
    )

    print("\nOutput:")
    print(OUTPUT_FILE)


# ---------------------------------------------------------
# 14. RUN SCRIPT
# ---------------------------------------------------------

# This means:
#
# Run transform_netflix() only when this file is
# executed directly:
#
# python scripts/transform.py
#
# It will NOT automatically run if this file is
# imported into another Python script.
if __name__ == "__main__":
    transform_netflix()