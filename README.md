# Jira Automation

Extracts tickets from a Jira board that are either **In Progress** or **closed within the last 14 days**, and outputs them to a JSON file.

## Requirements

- Python 3.11+
- A Jira Cloud account with an API token

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Copy the example env file and fill in your values:
   ```bash
   cp .env.example .env
   ```

3. Run the script:
   ```bash
   python3 jira_extract.py
   ```

## Configuration

| Variable | Required | Description | Example for Tech-Int Board |
|---|---|---|---|
| `JIRA_BASE_URL` | Yes | Your Jira Cloud URL, e.g. `https://your-org.atlassian.net` | https://input-output.atlassian.net/ |
| `JIRA_EMAIL` | Yes | The email address associated with your Atlassian account | martin.ross@iohk.io |
| `JIRA_API_TOKEN` | Yes | API token generated from [Atlassian account settings](https://id.atlassian.net/manage-profile/security/api-tokens) | - |
| `JIRA_BOARD_ID` | Yes | Numeric board ID — visible in the URL when viewing the board | 7855 |
| `JIRA_ASSIGNEE_FILTER` | No | Set to `currentUser()` to return only your tickets, or leave blank for all assignees | - |
| `OUTPUT_FILE` | No | Output filename (default: `tickets.json`) | - |

## Output

```json
{
  "extracted_at": "2026-06-01T10:25:21.276395+00:00",
  "count": 2,
  "tickets": [
    {
      "key": "TI-1300",
      "summary": "Example ticket name",
      "status": "In Progress"
    }
  ]
}
```
