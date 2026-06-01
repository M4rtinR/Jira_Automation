#!/usr/bin/env python3
"""
Extract Jira tickets that are In Progress or closed within the last 14 days.
Outputs a JSON file with summary and status for each matching ticket.
"""

import json
import os
import sys
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE_URL = os.environ["JIRA_BASE_URL"].rstrip("/")
JIRA_EMAIL = os.environ["JIRA_EMAIL"]
JIRA_API_TOKEN = os.environ["JIRA_API_TOKEN"]
BOARD_ID = os.environ["JIRA_BOARD_ID"]
ASSIGNEE_FILTER = os.environ.get("JIRA_ASSIGNEE_FILTER", "")  # e.g. "currentUser()" or empty for all
OUTPUT_FILE = os.environ.get("OUTPUT_FILE", "tickets.json")

AUTH = (JIRA_EMAIL, JIRA_API_TOKEN)
HEADERS = {"Accept": "application/json"}


def build_jql() -> str:
    clauses = [
        'status = "In Progress"',
        '(statusCategory = Done AND updated >= "-14d")',
    ]
    base = f"({' OR '.join(clauses)})"

    if ASSIGNEE_FILTER:
        return f"{base} AND assignee = {ASSIGNEE_FILTER}"
    return base


def fetch_issues(jql: str) -> list[dict]:
    url = f"{JIRA_BASE_URL}/rest/agile/1.0/board/{BOARD_ID}/issue"
    issues = []
    start = 0

    while True:
        params = {
            "jql": jql,
            "startAt": start,
            "maxResults": 100,
            "fields": "summary,status",
        }

        response = requests.get(url, headers=HEADERS, auth=AUTH, params=params)
        response.raise_for_status()
        data = response.json()

        issues.extend(data["issues"])
        start += len(data["issues"])

        if start >= data["total"]:
            break

    return issues


def format_issues(issues: list[dict]) -> list[dict]:
    return [
        {
            "key": issue["key"],
            "summary": issue["fields"]["summary"].strip(),
            "status": issue["fields"]["status"]["name"],
        }
        for issue in issues
    ]


def main() -> None:
    jql = build_jql()
    print(f"JQL: {jql}")

    try:
        issues = fetch_issues(jql)
    except requests.HTTPError as e:
        print(f"Jira API error: {e.response.status_code} {e.response.text}", file=sys.stderr)
        sys.exit(1)

    tickets = format_issues(issues)

    output = {
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "count": len(tickets),
        "tickets": tickets,
    }

    with open(OUTPUT_FILE, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Extracted {len(tickets)} tickets → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
