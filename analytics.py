import pandas as pd
from sqlalchemy import text
from database import engine


def load_table(table):

    query = f"SELECT * FROM {table}"

    return pd.read_sql(query,engine)


def activation_rate():

    query = """
    SELECT
        COUNT(signup_date) AS total,
        COUNT(activation_date) AS activated
    FROM lifecycle_summary
    """

    df = pd.read_sql(query,engine)

    total = df["total"][0]
    activated = df["activated"][0]

    if total == 0:
        return 0

    return round((activated/total)*100,2)


def churn_rate():

    query = """
    SELECT
        COUNT(activation_date) AS active,
        COUNT(churn_date) AS churned
    FROM lifecycle_summary
    """

    df = pd.read_sql(query,engine)

    active = df["active"][0]
    churned = df["churned"][0]

    if active == 0:
        return 0

    return round((churned/active)*100,2)