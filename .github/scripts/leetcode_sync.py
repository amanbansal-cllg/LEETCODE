#!/usr/bin/env python3
"""Pulls accepted LeetCode solutions into this repo, in LeetHub's layout.

Runs from the repo root (see .github/workflows/leetcode-sync.yml). It needs
the LEETCODE_SESSION cookie in the environment, because LeetCode only shows
your code to you. Standard library only.

What one run does:
  1. adds a folder for every solved problem that has none yet;
  2. refreshes the code of a problem you solved again recently;
  3. keeps the topic list in README.md and the counts in stats.json in step.
Each problem is its own commit. Pushing is left to the workflow.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

SESSION = os.environ.get("LEETCODE_SESSION", "").strip()
CSRF = os.environ.get("LEETCODE_CSRF_TOKEN", "").strip()
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "amanbansal-cllg/LEETCODE")
START, END = "<!---LeetCode Topics Start-->", "<!---LeetCode Topics End-->"
EXT = {"cpp": "cpp", "c": "c", "java": "java", "python": "py", "python3": "py", "javascript": "js",
       "typescript": "ts", "csharp": "cs", "golang": "go", "rust": "rs", "kotlin": "kt", "swift": "swift",
       "ruby": "rb", "scala": "scala", "php": "php", "dart": "dart", "mysql": "sql", "mssql": "sql",
       "oraclesql": "sql", "postgresql": "sql", "pythondata": "py", "bash": "sh"}


def fail(msg):
    print("::error::" + msg)
    sys.exit(1)


def api(query, variables=None):
    """One GraphQL call to LeetCode. The cookie is sent, never printed."""
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0",
               "Referer": "https://leetcode.com/", "Origin": "https://leetcode.com"}
    cookie = []
    if SESSION:
        cookie.append("LEETCODE_SESSION=" + SESSION)
    if CSRF:
        cookie.append("csrftoken=" + CSRF)
        headers["x-csrftoken"] = CSRF
    if cookie:
        headers["Cookie"] = "; ".join(cookie)
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://leetcode.com/graphql", body, headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.load(r)
            if out.get("errors"):
                raise RuntimeError(out["errors"][0].get("message", "GraphQL error"))
            time.sleep(0.4)
            return out["data"]
        except urllib.error.HTTPError as e:
            last = "LeetCode answered HTTP %d" % e.code
        except Exception as e:  # network hiccup, bad JSON, GraphQL error
            last = "%s: %s" % (type(e).__name__, e)
        time.sleep(3 + attempt * 4)
    fail("Could not reach LeetCode (%s)." % last)


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def git(*args):
    subprocess.run(["git"] + list(args), check=True)


def folder_of(q):
    return "%04d-%s" % (int(q["questionFrontendId"]), q["titleSlug"])


def code_file(folder):
    """The solution file LeetHub or this script put in a problem folder."""
    for name in sorted(os.listdir(folder)):
        if name.startswith(os.path.basename(folder) + "."):
            return os.path.join(folder, name)
    return None


def solved_problems():
    out, skip = [], 0
    while True:
        page = api("query($f:QuestionListFilterInput,$k:Int){questionList(categorySlug:\"\",limit:100,skip:$k,filters:$f)"
                   "{totalNum data{questionFrontendId title titleSlug difficulty topicTags{name}}}}",
                   {"f": {"status": "AC"}, "k": skip})["questionList"]
        out += page["data"]
        skip += 100
        if skip >= page["totalNum"] or not page["data"]:
            return out


def latest_accepted(slug):
    subs = api("query($s:String!){questionSubmissionList(offset:0,limit:20,questionSlug:$s,status:10)"
               "{submissions{id lang timestamp}}}", {"s": slug})["questionSubmissionList"]["submissions"] or []
    return subs[0]["id"] if subs else None


def details(submission_id):
    return api("query($id:Int!){submissionDetails(submissionId:$id){code runtimeDisplay runtimePercentile "
               "memoryDisplay memoryPercentile lang{name}}}", {"id": int(submission_id)})["submissionDetails"]


def statement(q):
    content = api("query($s:String!){question(titleSlug:$s){content}}", {"s": q["titleSlug"]})["question"]["content"]
    return ('<h2><a href="https://leetcode.com/problems/%s">%s. %s</a></h2><h3>%s</h3><hr>%s'
            % (q["titleSlug"], q["questionFrontendId"], q["title"], q["difficulty"], content or ""))


def load_stats():
    stats = {"leetcode": {"easy": 0, "hard": 0, "medium": 0, "shas": {}, "solved": 0}}
    if os.path.exists("stats.json"):
        with open("stats.json", encoding="utf-8") as f:
            stats = json.load(f)
    stats["leetcode"].setdefault("shas", {})
    return stats


def save_stats(stats):
    lc = stats["leetcode"]
    counts = {"easy": 0, "medium": 0, "hard": 0}
    for name, entry in lc["shas"].items():
        if isinstance(entry, dict) and entry.get("difficulty") in counts and os.path.isdir(name):
            counts[entry["difficulty"]] += 1
    lc.update(counts)
    lc["solved"] = sum(counts.values())
    with open("stats.json", "wb") as f:
        f.write(json.dumps(stats, separators=(",", ":")).encode())


def add_topics(folder, tags, stats):
    """Adds one problem to the topic list in README.md, keeping LeetHub's layout."""
    readme = open("README.md", encoding="utf-8").read() if os.path.exists("README.md") else "# LeetCode\n"
    if START in readme and END in readme:
        head, rest = readme.split(START, 1)
        old, tail = rest.split(END, 1)
    else:
        head, old, tail = readme.rstrip("\n") + "\n\n", "", "\n"
    topics, current = {}, None
    for line in old.splitlines():
        m = re.match(r"## (.+)$", line)
        row = re.match(r"\| \[([^\]]+)\]", line)
        if m:
            current = m.group(1).strip()
            topics.setdefault(current, set())
        elif row and current:
            topics[current].add(row.group(1))
    for tag in tags:
        topics.setdefault(tag["name"], set()).add(folder)
    block = START + "\n# LeetCode Topics\n"
    for name, items in topics.items():
        block += "## %s\n|  |\n| ------- |\n" % name
        for item in sorted(items):
            block += "| [%s](https://github.com/%s/tree/master/%s) |\n" % (item, GH_REPO, item)
    data = (head + block + END + tail).encode()
    with open("README.md", "wb") as f:
        f.write(data)
    stats["leetcode"]["shas"]["README.md"] = {"": blob_sha(data)}


def write_solution(q, sub, stats, with_statement):
    folder = folder_of(q)
    os.makedirs(folder, exist_ok=True)
    old = code_file(folder)
    ext = EXT.get(sub["lang"]["name"], sub["lang"]["name"])
    name = "%s.%s" % (folder, ext)
    code = sub["code"].encode()
    if old and os.path.basename(old) != name:
        os.remove(old)
    with open(os.path.join(folder, name), "wb") as f:
        f.write(code)
    entry = stats["leetcode"]["shas"].get(folder)
    if not isinstance(entry, dict):
        entry = {}
    entry = {k: v for k, v in entry.items() if k in ("README.md", "difficulty", "NOTES.md")}
    entry[name] = blob_sha(code)
    if with_statement or not os.path.exists(os.path.join(folder, "README.md")):
        text = statement(q).encode()
        with open(os.path.join(folder, "README.md"), "wb") as f:
            f.write(text)
        entry["README.md"] = blob_sha(text)
    entry["difficulty"] = q["difficulty"].lower()
    stats["leetcode"]["shas"][folder] = entry


def result_line(sub):
    return "Time: %s (%.2f%%), Space: %s (%.2f%%)" % (
        sub.get("runtimeDisplay") or "n/a", sub.get("runtimePercentile") or 0,
        sub.get("memoryDisplay") or "n/a", sub.get("memoryPercentile") or 0)


def main():
    if not SESSION:
        fail("The LEETCODE_SESSION secret is not set. Add it under Settings > Secrets and variables > Actions.")
    who = api("{userStatus{isSignedIn username}}")["userStatus"]
    if not who["isSignedIn"]:
        fail("LeetCode did not accept the session cookie: it has expired or was copied wrongly. "
             "Sign in to leetcode.com, copy the new LEETCODE_SESSION cookie and update the secret.")
    print("signed in to LeetCode as %s" % who["username"])

    solved = solved_problems()
    by_slug = {q["titleSlug"]: q for q in solved}
    stats = load_stats()
    added = refreshed = 0

    # 1. problems that have no folder yet
    for q in sorted(solved, key=folder_of):
        folder = folder_of(q)
        if os.path.isdir(folder) and code_file(folder):
            continue
        sid = latest_accepted(q["titleSlug"])
        if not sid:
            print("skipped %s: no accepted submission found" % folder)
            continue
        sub = details(sid)
        write_solution(q, sub, stats, with_statement=True)
        add_topics(folder, q["topicTags"], stats)
        save_stats(stats)
        git("add", "-A")
        git("commit", "-q", "-m", "Add %s - %s" % (folder, result_line(sub)))
        print("added %s" % folder)
        added += 1

    # 2. problems solved again recently: keep the newest accepted code
    recent = api("query($u:String!){recentAcSubmissionList(username:$u,limit:20){id titleSlug}}",
                 {"u": who["username"]})["recentAcSubmissionList"] or []
    seen = set()
    for r in recent:
        q = by_slug.get(r["titleSlug"])
        if not q or r["titleSlug"] in seen:
            continue
        seen.add(r["titleSlug"])
        folder = folder_of(q)
        path = code_file(folder) if os.path.isdir(folder) else None
        if not path:
            continue
        sub = details(r["id"])
        with open(path, "rb") as f:
            if f.read() == sub["code"].encode():
                continue
        write_solution(q, sub, stats, with_statement=False)
        save_stats(stats)
        git("add", "-A")
        git("commit", "-q", "-m", "Update %s - %s" % (folder, result_line(sub)))
        print("updated %s" % folder)
        refreshed += 1

    print("done: %d solved on LeetCode, %d added, %d updated" % (len(solved), added, refreshed))


if __name__ == "__main__":
    main()
