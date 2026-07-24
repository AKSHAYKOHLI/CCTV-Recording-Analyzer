from analyzer.database import DatabaseManager

from config.settings import DATABASE


def get_database():

    return DatabaseManager(

        database=DATABASE["database"],

        user=DATABASE["user"],

        password=DATABASE["password"],

        host=DATABASE["host"],

        port=DATABASE["port"]

    )