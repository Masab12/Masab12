"""Adds a GitHub user's avatar to the wall in README.md. Newest first, at most 72 avatars."""

import re
import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- WALL:START -->", "<!-- WALL:END -->"
LIMIT = 72


def main(login: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", login):
        sys.exit(f"not a GitHub username: {login!r}")
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    body, tail = rest.split(END, 1)
    logins = re.findall(r'title="([^"]+)"', body)
    if login.lower() in (name.lower() for name in logins):
        print(f"{login} is already on the wall")
        return
    logins = [login, *logins][:LIMIT]
    tiles = "\n".join(
        f'<a href="https://github.com/{name}" title="{name}"><img src="https://github.com/{name}.png?size=88" width="44" height="44" alt="{name}"></a>'
        for name in logins
    )
    README.write_text(f"{head}{START}\n{tiles}\n{END}{tail}", encoding="utf-8")
    print(f"added {login}")


if __name__ == "__main__":
    main(sys.argv[1])
