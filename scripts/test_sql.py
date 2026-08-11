from sqlalchemy import create_engine, text


# ---------------------------------------------------------
# SQL SERVER CONNECTION SETTINGS
# ---------------------------------------------------------

SERVER = r"localhost\SQLEXPRESS"
DATABASE = "NetflixAnalytics"


# ---------------------------------------------------------
# CREATE CONNECTION STRING
# ---------------------------------------------------------

connection_string = (
    "mssql+pyodbc://@"
    f"{SERVER}/"
    f"{DATABASE}"
    "?driver=ODBC+Driver+18+for+SQL+Server"
    "&trusted_connection=yes"
    "&TrustServerCertificate=yes"
)


# ---------------------------------------------------------
# CREATE SQLALCHEMY ENGINE
# ---------------------------------------------------------

engine = create_engine(
    connection_string
)


# ---------------------------------------------------------
# TEST CONNECTION
# ---------------------------------------------------------

with engine.connect() as connection:

    result = connection.execute(
        text("SELECT DB_NAME()")
    )

    database_name = result.scalar()

    print(
        f"Connected successfully to: "
        f"{database_name}"
    )