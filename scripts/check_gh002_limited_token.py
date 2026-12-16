"""Check real read access without printing the supplied credential or response body."""
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

REPOSITORIES = ("SecureCode-GT-Protected", "SecureCode-GT-Unprotected", "SecureCode-GT-Ruleset")
PATHS = ("actions/permissions", "branches/main/protection", "rules/branches/main")


def main():
    token = os.environ.get("GT_LIMITED_TOKEN")
    if not token:
        print("GT_LIMITED_TOKEN is missing", file=sys.stderr)
        return 2
    identity_request = Request(
        "https://api.github.com/user",
        headers={"Authorization": f"Bearer {token}", "User-Agent": "SecureCode-GH002-audit",
                 "Accept": "application/vnd.github+json"},
    )
    try:
        with urlopen(identity_request, timeout=15) as response:
            identity_status = response.status
    except HTTPError as error:
        identity_status = error.code
    except (URLError, TimeoutError, OSError):
        print("Authenticated identity: technical error", file=sys.stderr)
        return 2
    print(f"Authenticated identity: {identity_status}")
    if identity_status != 200:
        print("Authentication was not confirmed; insufficient access is not established.")
        return 1
    responses = {}
    for repo in REPOSITORIES:
        for path in PATHS:
            request = Request(
                f"https://api.github.com/repos/forgerb/{repo}/{path}",
                headers={"Authorization": f"Bearer {token}", "User-Agent": "SecureCode-GH002-audit",
                         "Accept": "application/vnd.github+json"},
            )
            try:
                with urlopen(request, timeout=15) as response:
                    status = response.status
            except HTTPError as error:
                status = error.code
            except (URLError, TimeoutError, OSError):
                print(f"{repo} {path}: technical error", file=sys.stderr)
                return 2
            responses[(repo, path)] = status
            print(f"{repo} {path}: {status}")
    if responses[("SecureCode-GT-Protected", "branches/main/protection")] == 200:
        print("The token can read protected-branch configuration; it is not a valid insufficient-access control.")
        return 1
    if any(responses[(repo, "actions/permissions")] == 200 for repo in REPOSITORIES):
        print("The token can read the Administration capability probe; insufficient access is not established.")
        return 1
    if any(responses[(repo, "rules/branches/main")] != 200 for repo in REPOSITORIES):
        print("The token cannot observe branch rules; this is not the intended control.")
        return 1
    if any(responses[(repo, "actions/permissions")] not in (401, 403, 404) for repo in REPOSITORIES):
        print("Unexpected capability response; insufficient access is not established.")
        return 1
    print("Access-control preconditions satisfied; token contents were not printed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
