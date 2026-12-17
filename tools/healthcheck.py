"""Exit successfully only when the service returns HTTP 200."""

import argparse
import sys
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    url = parser.parse_args().url.rstrip("/") + "/health"
    try:
        with build_opener(NoRedirect).open(url, timeout=3) as response:
            return int(response.status != 200)
    except (HTTPError, OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
