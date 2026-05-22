from __future__ import annotations

import getpass
import sys

from .security import make_password_hash


def main() -> None:
    if len(sys.argv) >= 2:
        password = sys.argv[1]
    else:
        password = getpass.getpass("Admin password: ")
    print(make_password_hash(password))


if __name__ == "__main__":
    main()
