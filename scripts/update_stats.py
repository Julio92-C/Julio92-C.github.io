"""Write data/stats.json: GitHub contribution totals and the last-year calendar.

Run by .github/workflows/stats.yml every day; needs GH_TOKEN in the environment.
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone

USER = "Julio92-C"
QUERY = """query($u:String!){ user(login:$u){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC){totalCount}
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    totalRepositoriesWithContributedCommits
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
  } } }"""

req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
    headers={"Authorization": "bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"})
u = json.load(urllib.request.urlopen(req))["data"]["user"]
cc = u["contributionsCollection"]
out = {
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    "contributions": cc["contributionCalendar"]["totalContributions"],
    "commits": cc["totalCommitContributions"],
    "pull_requests": cc["totalPullRequestContributions"],
    "issues": cc["totalIssueContributions"],
    "repos_contributed": cc["totalRepositoriesWithContributedCommits"],
    "public_repos": u["repositories"]["totalCount"],
    "followers": u["followers"]["totalCount"],
    "calendar": [d["contributionCount"] for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]],
    "calendar_start": cc["contributionCalendar"]["weeks"][0]["contributionDays"][0]["date"],
}
path = os.path.join(os.path.dirname(__file__), "..", "data", "stats.json")
with open(path, "w") as f:
    json.dump(out, f, separators=(",", ":"))
print(out["contributions"], "contributions;", len(out["calendar"]), "days", file=sys.stderr)
