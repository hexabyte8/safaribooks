import argparse
import os
import sys
import time

from safaribooks import COOKIES_FILE, ORLY_BASE_HOST, save_cookies


def get_oreilly_cookies(cookie_file=None):
    try:
        import browser_cookie3
    except ImportError:
        raise RuntimeError(
            "Install browser-cookie3 with `python3 -m pip install browser-cookie3` "
            "or run `uv run --with browser-cookie3 python retrieve_cookies.py`."
        )

    kwargs = {"domain_name": ORLY_BASE_HOST}
    if cookie_file:
        kwargs["cookie_file"] = cookie_file
    cookies = browser_cookie3.firefox(**kwargs)
    for cookie in list(cookies):
        domain = cookie.domain.lstrip(".").lower()
        if (domain != ORLY_BASE_HOST and not domain.endswith("." + ORLY_BASE_HOST)
                or cookie.is_expired(time.time())):
            cookies.clear(cookie.domain, cookie.path, cookie.name)
    return cookies


def main():
    parser = argparse.ArgumentParser(description="Import O'Reilly cookies from Firefox.")
    parser.add_argument("--profile", help="Firefox profile directory containing cookies.sqlite")
    args = parser.parse_args()
    cookie_file = os.path.join(os.path.expanduser(args.profile), "cookies.sqlite") if args.profile else None
    if cookie_file and not os.path.isfile(cookie_file):
        parser.error("profile does not contain cookies.sqlite")
    try:
        cookies = get_oreilly_cookies(cookie_file)
        if not cookies:
            raise RuntimeError("No unexpired O'Reilly cookies found. Sign in with Firefox and try again.")
        save_cookies(cookies, COOKIES_FILE)
    except Exception as error:
        print("Could not import Firefox cookies: {}".format(error), file=sys.stderr)
        return 1
    print("O'Reilly cookies saved to {}".format(COOKIES_FILE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
