"""Fetch the LeetCode Daily Challenge for a date and the same date in each year back to 2020."""

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

GRAPHQL_URL = "https://leetcode.com/graphql"
BASE_URL = "https://leetcode.com"
START_DATE = dt.date(2020, 4, 1)
MAX_WORKERS = 2  # Be gentle with LeetCode; aggressive parallelism can trigger slow responses.
REQUEST_TIMEOUT = 60
MAX_RETRIES = 3
NETWORK_ERRORS = (urllib.error.URLError, RuntimeError, ValueError, TimeoutError)

MONTH_QUERY = """
query dailyCodingQuestionRecords($year: Int!, $month: Int!) {
  dailyCodingChallengeV2(year: $year, month: $month) {
    challenges {
      date
      link
      question {
        questionFrontendId
        title
        titleSlug
        difficulty
        acRate
        topicTags { name }
      }
    }
  }
}
"""

_month_cache = {}


def graphql(query, variables, operation_name):
    payload = json.dumps(
        {"query": query, "variables": variables, "operationName": operation_name}
    ).encode("utf-8")

    request = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "leetcode-daily-cli/1.0",
            "Referer": BASE_URL,
        },
    )

    # LeetCode's GraphQL endpoint can be intermittently slow or throttle bursts.
    # Retry transient network failures with exponential backoff.
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                body = json.loads(response.read().decode("utf-8"))
            break
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(
                    f"LeetCode GraphQL request failed after {MAX_RETRIES} attempts "
                    f"(timeout={REQUEST_TIMEOUT}s): {exc}"
                ) from exc
            delay = 2 ** (attempt + 1)
            if os.environ.get("LEETCODE_DEBUG") == "1":
                print(
                    f"DEBUG: request attempt {attempt + 1} failed: {exc}; "
                    f"retrying in {delay}s",
                    file=sys.stderr,
                )
            time.sleep(delay)
    else:  # Defensive; the loop either breaks or raises.
        raise RuntimeError(f"LeetCode GraphQL request failed: {last_error}")

    if body.get("errors"):
        raise RuntimeError(body["errors"][0].get("message", "GraphQL error"))
    return body.get("data") or {}


def normalize_challenge_date(value):
    """Return an API challenge date as YYYY-MM-DD.

    LeetCode has returned both date-only strings and ISO timestamps. Keep the
    date portion so timestamp formatting does not break exact-date lookups.
    """
    if value is None:
        raise ValueError("LeetCode returned a challenge without a date")

    if isinstance(value, (int, float)):
        # Be defensive in case the API ever returns a Unix timestamp.
        timestamp = value / 1000 if value > 10_000_000_000 else value
        return dt.datetime.fromtimestamp(timestamp, tz=dt.timezone.utc).date().isoformat()

    value = str(value).strip()
    try:
        return dt.date.fromisoformat(value[:10]).isoformat()
    except ValueError as exc:
        raise ValueError(f"Unrecognized LeetCode challenge date: {value!r}") from exc


def fetch_month(year, month):
    key = (year, month)
    if key in _month_cache:
        return _month_cache[key]

    data = graphql(
        MONTH_QUERY, {"year": year, "month": month}, "dailyCodingQuestionRecords"
    )
    if "dailyCodingChallengeV2" not in data:
        raise RuntimeError(
            f"LeetCode response did not contain dailyCodingChallengeV2 for {year}-{month:02d}"
        )

    daily = data["dailyCodingChallengeV2"]
    if daily is None:
        raise RuntimeError(
            f"LeetCode returned no daily-challenge data for {year}-{month:02d}"
        )

    challenges = {}
    for challenge in daily.get("challenges") or []:
        if not isinstance(challenge, dict):
            continue

        try:
            challenge_date = normalize_challenge_date(challenge.get("date"))
        except ValueError:
            if os.environ.get("LEETCODE_DEBUG") == "1":
                print(
                    f"DEBUG skipping malformed challenge entry for {year}-{month:02d}: {challenge}",
                    file=sys.stderr,
                )
            continue

        challenges[challenge_date] = challenge

    _month_cache[key] = challenges
    return challenges


def get_daily(day):
    challenges = fetch_month(day.year, day.month)
    challenge = challenges.get(day.isoformat())

    # A missing key can be a genuine non-challenge day, but include nearby
    # returned dates in the exception-free diagnostics when debugging is on.
    if challenge is None and os.environ.get("LEETCODE_DEBUG") == "1":
        returned = ", ".join(sorted(challenges)) or "<none>"
        print(
            f"DEBUG {day.year}-{day.month:02d}: API returned dates: {returned}",
            file=sys.stderr,
        )
    return challenge


def load_daily(day):
    try:
        return day, get_daily(day), None
    except NETWORK_ERRORS as exc:
        return day, None, exc


def format_entry(day, challenge, verbose):
    header = f"{day.isoformat()} ({day.strftime('%A')})"
    if challenge is None:
        return (
            f"{header}\n"
            "  No daily challenge was published for this date.\n"
        )

    q = challenge["question"]
    lines = [
        header,
        f"  {q['questionFrontendId']}. {q['title']}  [{q['difficulty']}]",
        f"  {BASE_URL}{challenge['link']}",
    ]
    if verbose:
        tags = ", ".join(t["name"] for t in q.get("topicTags", [])) or "-"
        lines.append(f"  Acceptance: {q['acRate']:.1f}%")
        lines.append(f"  Topics: {tags}")
    lines.append("")
    return "\n".join(lines)


def build_targets(base_day):
    targets = []
    for year in range(base_day.year, START_DATE.year - 1, -1):
        try:
            day = base_day.replace(year=year)
        except ValueError:
            # 29 Feb on a non-leap year falls back to 28 Feb.
            day = base_day.replace(year=year, day=28)
        if day >= START_DATE:
            targets.append(day)
    return targets


def sort_challenges(results):
    difficulty_order = {"Easy": 0, "Medium": 1, "Hard": 2}

    def sort_key(item):
        day, challenge = item
        if challenge is None:
            return (4, day)
        return (difficulty_order.get(challenge["question"].get("difficulty"), 3), day)

    results.sort(key=sort_key)
    return results


def format_link_list_entry(number, challenge):
    question = challenge["question"]
    return (
        f"{number}. [{question['title']}]({BASE_URL}{challenge['link']}) "
        f"({question['difficulty']})"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="LeetCode daily challenge for a date and the same date in every year back to 2020."
    )
    parser.add_argument(
        "-d",
        "--date",
        help="Base date as YYYY-MM-DD (default: today).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show acceptance rate and topic tags.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON instead of text.",
    )
    output_mode = parser.add_mutually_exclusive_group()
    output_mode.add_argument(
        "--list-only",
        "--links-only",
        dest="list_only",
        action="store_true",
        default=True,
        help="Print problem links and difficulty in Easy-to-Hard order (default).",
    )
    output_mode.add_argument(
        "--full",
        dest="list_only",
        action="store_false",
        help="Show detailed challenge information.",
    )
    args = parser.parse_args(argv)

    if args.date:
        try:
            base_day = dt.date.fromisoformat(args.date)
        except ValueError:
            parser.error("--date must be in YYYY-MM-DD format")
    else:
        base_day = dt.date.today()

    if base_day < START_DATE:
        parser.error("--date must be on or after 2020-04-01")

    results = []
    targets = build_targets(base_day)
    with ThreadPoolExecutor(max_workers=min(MAX_WORKERS, len(targets))) as pool:
        for day, challenge, error in pool.map(load_daily, targets):
            if error is not None:
                print(f"Failed to fetch {day.isoformat()}: {error}", file=sys.stderr)
                # Do not report a network failure as "No daily challenge found".
                continue
            results.append((day, challenge))
    sort_challenges(results)

    if args.json:
        payload = [
            {"date": day.isoformat(), "challenge": challenge} for day, challenge in results
        ]
        print(json.dumps(payload, indent=2))
        return 0

    if args.list_only:
        daily_challenge = next(
            (challenge for day, challenge in results if day == base_day), None
        )
        previous_challenges = [
            (day, challenge)
            for day, challenge in results
            if day < base_day and challenge is not None
        ]

        print("-----------------------------LCD-------------------------------")
        if daily_challenge is None:
            print("No daily challenge was published.")
        else:
            print(format_link_list_entry(1, daily_challenge))

        print()
        print("-----------------------------Previous Problems--------------")
        for number, (_, challenge) in enumerate(previous_challenges, start=1):
            print(format_link_list_entry(number, challenge))
        return 0

    print(f"LeetCode Daily Challenges on {base_day.strftime('%d %b')}, {START_DATE.year} to {base_day.year}")
    print("Sorted by difficulty: Easy, Medium, Hard")
    print("=" * 60)
    for day, challenge in results:
        print(format_entry(day, challenge, args.verbose), end="")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
