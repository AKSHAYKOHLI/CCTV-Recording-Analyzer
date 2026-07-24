from pathlib import Path
import configparser
import sys

if getattr(sys, "frozen", False):

    base_path = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))

else:

    base_path = Path(__file__).resolve().parent.parent

config_path = base_path / "config.ini"

if not config_path.exists():

    raise FileNotFoundError(
        "\nConfiguration file 'config.ini' was not found.\n\n"
        "Please place a valid config.ini next to the application."
    )

config = configparser.ConfigParser()
config.read(config_path)


DATABASE = {

    "database": config.get(
        "DATABASE",
        "database"
    ),

    "user": config.get(
        "DATABASE",
        "user"
    ),

    "password": config.get(
        "DATABASE",
        "password"
    ),

    "host": config.get(
        "DATABASE",
        "host"
    ),

    "port": config.get(
        "DATABASE",
        "port"
    )

}

if not DATABASE["password"].strip():

    raise ValueError(

        "Database password is empty.\n"
        "Please edit config.ini before running the application."

    )