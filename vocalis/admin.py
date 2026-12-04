import argparse
import getpass

from .store import create_admin


def main():
    parser = argparse.ArgumentParser(description="Provision a local VOCALIS AI organization.")
    parser.add_argument("organization")
    parser.add_argument("email")
    args = parser.parse_args()
    password = getpass.getpass("New account password: ")
    if password != getpass.getpass("Repeat password: "):
        parser.error("Passwords do not match.")
    create_admin(args.organization, args.email, password)


if __name__ == "__main__":
    main()
