# LeetCode Daily Challenge CLI

`leetcode_daily.py` is a dependency-free Python command-line tool for browsing LeetCode Daily Coding Challenges. It shows a full Monday-to-Sunday week, or a single date, together with the problems LeetCode published on the same dates in every earlier year since daily challenges began on **2020-04-01**.

Use it to plan a week of practice, revisit daily problems you missed, or export challenge data as JSON.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Command-line options](#command-line-options)
- [Examples](#examples)
- [Text output](#text-output)
- [JSON output](#json-output)
- [How it works](#how-it-works)
- [Network behavior and debugging](#network-behavior-and-debugging)
- [Troubleshooting](#troubleshooting)
- [Code overview](#code-overview)

## Features

- **Week view (default):** Monday to Sunday of the selected week, plus the same dates in each earlier year back to 2020-04-01.
- **Week navigation:** jump to any week with `--date`, or move backward and forward with `--week-offset`.
- **Single-date view:** `--day` shows one date and the same date in every earlier year.
- **Sorted by difficulty:** results are ordered Easy, Medium, Hard, then by date.
- **No duplicates in the compact week view:** a problem LeetCode reused on several dates is listed once.
- **Three output styles:** compact Markdown links (default), detailed text (`--full`, optionally with `--verbose`), or JSON (`--json`).
- **Leap-year aware:** in the single-date view, 29 February maps to 28 February in non-leap years.
- **UTC-aware "today":** `--day` follows LeetCode's date, which changes at 00:00 UTC.
- **Resilient fetching:** each month is fetched once, with limited concurrency, timeouts, and retries with exponential backoff.
- **No setup:** standard library only; no API key, login, or `pip install` required.

## Requirements

- Python 3.8 or newer
- Internet access to `https://leetcode.com`

## Quick start

Run the script from this directory:

```powershell
python leetcode_daily.py
```

This prints the current week, based on your local date, and the same dates in earlier years as numbered Markdown links grouped by difficulty.

> Use `py` on Windows or `python3` on macOS/Linux if `python` is not on your `PATH`.

Other common commands:

```powershell
# Today's daily challenge and the same date in earlier years
python leetcode_daily.py --day

# Last week
python leetcode_daily.py --week-offset -1

# Detailed output with acceptance rate and topic tags
python leetcode_daily.py --full --verbose

# All options
python leetcode_daily.py --help
```

## Command-line options

```text
usage: leetcode_daily.py [-h] [-d DATE] [-w N | --day] [-v] [--json]
                         [--list-only | --full]
```

### Selecting dates

| Option | Description | Default |
|---|---|---|
| `-d`, `--date YYYY-MM-DD` | Week view: any date in the week to show. With `--day`: the date to show. | Week view: today's local date. With `--day`: LeetCode's current UTC date. |
| `-w`, `--week-offset N` | Move `N` weeks from the selected week. `-1` is the previous week and `1` is the next week. | `0` |
| `--day` | Show a single date and the same date in each earlier year instead of a week. | Off |

`--week-offset` and `--day` cannot be combined.

### Choosing output

| Option | Description |
|---|---|
| `--list-only`, `--links-only` | Compact, numbered list of problem links with difficulty. **Default.** |
| `--full` | Detailed entries with date, weekday, problem number, title, difficulty, and link. |
| `-v`, `--verbose` | With `--full`, also show acceptance rate and topic tags. No effect on the compact list. |
| `--json` | Print JSON instead of text. Takes precedence over `--list-only` and `--full`. |

`--list-only` and `--full` cannot be combined.

## Examples

| Goal | Command |
|---|---|
| Current week | `python leetcode_daily.py` |
| Previous week | `python leetcode_daily.py -w -1` |
| Next week: earlier years' problems for the coming dates | `python leetcode_daily.py -w 1` |
| Week containing a specific date | `python leetcode_daily.py --date 2025-03-12` |
| Two weeks before that week | `python leetcode_daily.py --date 2025-03-12 -w -2` |
| Detailed week with acceptance rate and topics | `python leetcode_daily.py --date 2025-03-12 --full -v` |
| Today's challenge across years | `python leetcode_daily.py --day` |
| One date across years | `python leetcode_daily.py --day --date 2025-03-12` |
| One date across years, detailed | `python leetcode_daily.py --day --date 2025-03-12 --full -v` |
| Week as JSON | `python leetcode_daily.py --date 2025-03-12 --json` |
| One date across years as JSON | `python leetcode_daily.py --day --date 2025-03-12 --json` |

Without `--day`, `--date` always selects a week.

## Text output

The samples below use `--date 2025-03-12` and are trimmed with `...`.

### Compact week view (default)

```text
LeetCode daily problems for Mon 2025-03-10 to Sun 2025-03-16 and the same dates back to 2020

---------------------------Easy (5)----------------------------
1. [Valid Parentheses](https://leetcode.com/problems/valid-parentheses/) (Easy)
2. [Symmetric Tree](https://leetcode.com/problems/symmetric-tree/) (Easy)
...

--------------------------Medium (29)--------------------------
1. [Integer to Roman](https://leetcode.com/problems/integer-to-roman/) (Medium)
2. [Coin Change](https://leetcode.com/problems/coin-change/) (Medium)
...
```

- Each difficulty section is numbered from 1, and its count is the number of **unique** problems.
- Dates without a published challenge are omitted.
- Each line is a Markdown link, so the list can be pasted straight into notes.

### Detailed week view (`--full --verbose`)

```text
LeetCode daily problems for Mon 2025-03-10 to Sun 2025-03-16 and the same dates back to 2020
Grouped by difficulty: Easy, Medium, Hard
============================================================
---------------------------Easy (5)----------------------------
2022-03-13 (Sunday)
  20. Valid Parentheses  [Easy]
  https://leetcode.com/problems/valid-parentheses/
  Acceptance: 45.5%
  Topics: String, Stack, Bracket Sequences

2023-03-13 (Monday)
  101. Symmetric Tree  [Easy]
  https://leetcode.com/problems/symmetric-tree/
  Acceptance: 62.4%
  Topics: Tree, Depth-First Search, Breadth-First Search, Binary Tree
...
```

- Each **date** gets its own entry, so a reused problem appears under every date it was published and section counts are dates.
- `Acceptance` and `Topics` lines appear only with `--verbose`. Acceptance rates are live values and change over time.
- If any date has no published challenge, a final `No challenge` section lists it.

### Compact single-date view (`--day`)

```text
-----------------------------LCD-------------------------------
1. [Maximum Count of Positive Integer and Negative Integer](https://leetcode.com/problems/maximum-count-of-positive-integer-and-negative-integer/) (Easy)

-----------------------------Previous Problems--------------
1. [Check If a String Contains All Binary Codes of Size K](https://leetcode.com/problems/check-if-a-string-contains-all-binary-codes-of-size-k/) (Medium)
2. [Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/) (Medium)
3. [Remove Zero Sum Consecutive Nodes from Linked List](https://leetcode.com/problems/remove-zero-sum-consecutive-nodes-from-linked-list/) (Medium)
4. [Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) (Hard)
```

- `LCD` is the LeetCode Daily for the selected date. If none was published, it shows `No daily challenge was published.`
- `Previous Problems` lists the same date in earlier years, ordered by difficulty and then date.

### Detailed single-date view (`--day --full`)

```text
LeetCode Daily Challenges on 12 Mar, 2020 to 2025
Sorted by difficulty: Easy, Medium, Hard
============================================================
2025-03-12 (Wednesday)
  2529. Maximum Count of Positive Integer and Negative Integer  [Easy]
  https://leetcode.com/problems/maximum-count-of-positive-integer-and-negative-integer/

2021-03-12 (Friday)
  1461. Check If a String Contains All Binary Codes of Size K  [Medium]
...
```

Add `--verbose` for acceptance rate and topic tags. A date without a challenge shows `No daily challenge was published for this date.`

## JSON output

`--json` writes indented JSON to standard output. `--verbose`, `--list-only`, and `--full` do not change it.

### Week view

```jsonc
{
  "week_start": "2025-03-10",
  "week_end": "2025-03-16",
  "problems": {
    "Easy": [
      { "date": "2022-03-13", "challenge": { /* challenge object */ } }
      // ...one entry per date, ordered by date
    ],
    "Medium": [ /* ... */ ],
    "Hard": [ /* ... */ ]
  },
  "dates_without_challenge": []
}
```

- Each difficulty lists **every** matching date. Unlike the compact text view, reused problems are not deduplicated.
- `dates_without_challenge` lists requested dates that have no published challenge.
- Dates the script skips, before 2020-04-01 or not yet published, appear in neither list.

### Single-date view

A list of `date` and `challenge` pairs ordered by difficulty, then date. `challenge` is `null` when no challenge was published for that date. First entry shown:

```json
[
  {
    "date": "2025-03-12",
    "challenge": {
      "date": "2025-03-12",
      "link": "/problems/maximum-count-of-positive-integer-and-negative-integer/",
      "question": {
        "questionFrontendId": "2529",
        "title": "Maximum Count of Positive Integer and Negative Integer",
        "titleSlug": "maximum-count-of-positive-integer-and-negative-integer",
        "difficulty": "Easy",
        "acRate": 74.21594023350978,
        "topicTags": [
          { "name": "Array" },
          { "name": "Binary Search" },
          { "name": "Counting" }
        ]
      }
    }
  }
]
```

### Challenge object

| Field | Description |
|---|---|
| `date` | Challenge date as returned by LeetCode |
| `link` | Problem path; prefix it with `https://leetcode.com` for the full URL |
| `question.questionFrontendId` | Problem number shown on LeetCode, as a string |
| `question.title` | Problem title |
| `question.titleSlug` | URL slug; used to remove duplicates in the compact week view |
| `question.difficulty` | `Easy`, `Medium`, or `Hard` |
| `question.acRate` | Acceptance rate as a percentage |
| `question.topicTags` | Topic tags as a list of `{ "name": ... }` objects |

### Using the JSON

PowerShell:

```powershell
$week = python leetcode_daily.py --date 2025-03-12 --json | Out-String | ConvertFrom-Json
$week.problems.Hard | ForEach-Object { $_.challenge.question.title }
```

bash with `jq`:

```bash
python3 leetcode_daily.py --date 2025-03-12 --json | jq -r '.problems.Hard[].challenge.question.title'
```

## How it works

1. **Pick the base date** from `--date`; otherwise use today's local date for the week view or LeetCode's UTC date for `--day`.
2. **Build the target dates.**
   - Week view: find Monday to Sunday of the selected week, apply `--week-offset`, then repeat that span one year earlier at a time until it ends before 2020-04-01. The whole span is shifted, so leap years keep 29 February and no date appears twice. Dates before 2020-04-01 or after LeetCode's current date are skipped, so a future week shows the problems from the same dates in earlier years.
   - Single-date view: take the selected date and the same date in each earlier year back to 2020-04-01.
3. **Fetch** each required month once from LeetCode's GraphQL API (`dailyCodingChallengeV2`), running up to two requests in parallel and caching the results for the run.
4. **Match, sort, and print:** look up each target date, sort by difficulty (Easy, Medium, Hard, then dates without a challenge) and date, and render text or JSON.

> The tool relies on LeetCode's public but undocumented GraphQL API, which can change without notice.

## Network behavior and debugging

| Setting | Value |
|---|---|
| Endpoint | `https://leetcode.com/graphql` |
| Parallel month requests | 2 |
| Timeout per request | 60 seconds |
| Attempts per request | 3, waiting 2 seconds and then 4 seconds between attempts |

- If a month still fails after all attempts, or LeetCode returns a GraphQL error, the script prints `Failed to fetch <dates>: <error>` to standard error and omits those dates. A fetch failure is never reported as a missing challenge.
- Malformed challenge entries in a response are skipped.
- Argument errors exit with status `2`. Fetch failures are reported but do not change the exit status.

Set `LEETCODE_DEBUG=1` to print extra diagnostics to standard error:

- each failed attempt and its retry delay
- skipped malformed challenge entries
- the dates LeetCode returned for a month when a requested date has no challenge

PowerShell:

```powershell
$env:LEETCODE_DEBUG = "1"
python leetcode_daily.py --day
Remove-Item Env:LEETCODE_DEBUG
```

bash:

```bash
LEETCODE_DEBUG=1 python3 leetcode_daily.py --day
```

## Troubleshooting

Argument errors are printed after the usage line as `leetcode_daily.py: error: <message>`.

| Message or symptom | Cause and fix |
|---|---|
| `--date must be in YYYY-MM-DD format` | Use an ISO date such as `2025-03-12`. |
| `--date must be on or after 2020-04-01` | `--day` needs a date on or after the first daily challenge. |
| `the selected week ends before 2020-04-01, when LeetCode daily challenges began` | Choose a later `--date` or a smaller negative `--week-offset`. |
| `argument -w/--week-offset: not allowed with argument --day` | `--week-offset` only applies to the week view. Use one or the other. |
| `the selected week is outside the supported date range` | `--week-offset` is too large. Use a smaller value. |
| `Failed to fetch <dates>: LeetCode GraphQL request failed after 3 attempts ...` | Check your connection to `leetcode.com`, wait briefly, and retry. Run with `LEETCODE_DEBUG=1` for details. |
| `--day` shows yesterday's challenge | LeetCode switches to the next challenge at 00:00 UTC (05:30 IST). Pass `--date` to choose an exact date. |
| The current week is missing today or later dates | Dates LeetCode has not published yet are skipped. They appear once published. |

## Code overview

Everything lives in [leetcode_daily.py](leetcode_daily.py).

| Constant | Value | Purpose |
|---|---|---|
| `START_DATE` | `2020-04-01` | Earliest date queried |
| `MAX_WORKERS` | `2` | Parallel month requests |
| `REQUEST_TIMEOUT` | `60` | Seconds per HTTP request |
| `MAX_RETRIES` | `3` | Attempts per request |

| Function | Responsibility |
|---|---|
| `main` | Parses arguments, resolves the base date, and renders the single-date view |
| `show_week` | Builds and renders the week view as text or JSON |
| `graphql` | Sends a GraphQL request with retries and exponential backoff |
| `fetch_month` | Fetches one month of challenges keyed by date and caches it |
| `fetch_results`, `load_month`, `get_daily` | Fetch the required months in parallel and pair each target date with its challenge |
| `normalize_challenge_date` | Converts LeetCode dates, ISO timestamps, or Unix timestamps to `YYYY-MM-DD` |
| `week_bounds` | Returns Monday and Sunday of the selected week |
| `build_week_targets` | Lists week dates across years, skipping unsupported and unpublished dates |
| `build_targets` | Lists the single-date view's dates across years |
| `shift_years` | Moves a date by whole years, mapping 29 February to 28 February when needed |
| `leetcode_today` | Returns LeetCode's current UTC date |
| `sort_challenges` | Sorts by difficulty, then date |
| `group_by_difficulty` | Splits results into difficulty groups and dates without a challenge |
| `unique_problems` | Removes reused problems by `titleSlug` |
| `format_entry`, `format_link_list_entry`, `section_header` | Format text output |

`main()` accepts an argument list, so the CLI can also be called from Python:

```python
from leetcode_daily import main

main(["--day", "--date", "2025-03-12", "--full"])
```
