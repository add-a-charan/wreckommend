import argparse

from navidrome_client import NavidromeClient

from settings import Settings
from database import initialize_database


def main():
    parser = argparse.ArgumentParser(
        prog="Wreckommend",
        description="CLI Music Recommender For Navidrome Servers. Discover Tracks Not In Your Library.",
    )
    parser.add_argument(
        "-i", "--init-db", action="store_true", help="Initialize database schema"
    )
    args = parser.parse_args()

    if args.init_db:
        settings = Settings()
        initialize_database(settings)
        print("Successfully initialized database.")
        return

    parser.print_help()

    # navidrome_client = NavidromeClient(
    #     settings.navidrome_server_url,
    #     settings.navidrome_user,
    #     settings.navidrome_password,
    # )


if __name__ == "__main__":
    main()
