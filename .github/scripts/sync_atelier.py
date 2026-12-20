import datetime
import json
import os
import re
import urllib.request

TOKEN = os.environ["GITHUB_TOKEN"]
USER = os.environ.get("GITHUB_USER", "Rawda-Hafez")

FEATURED = {
    "Deepfake-Detection": "proj-deepfake",
    "FoodieAI-Smart-Nutrition": "proj-foodie",
    "Sign-Language-Recognition": "proj-asl",
    "image-processing-filters": "proj-studio",
    "ExaminationSystem": "proj-exam",
}


def gh_graphql(query: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "atelier-sync",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())["data"]


def main():
    q = f'''
    query {{
      user(login: "{USER}") {{
        contributionsCollection {{
          contributionCalendar {{ totalContributions }}
        }}
        repositories(first: 50, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {{
          totalCount
          nodes {{
            name
            stargazerCount
            pushedAt
          }}
        }}
      }}
    }}
    '''
    data = gh_graphql(q)["user"]
    total_contribs = str(data["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    repos = data["repositories"]["nodes"]
    repo_count = str(data["repositories"]["totalCount"])
    total_stars = str(sum(r["stargazerCount"] for r in repos))

    repo_map = {r["name"]: r for r in repos}
    for rname, base in FEATURED.items():
        info = repo_map.get(rname)
        if not info:
            continue
        stars = info["stargazerCount"]
        dt = datetime.datetime.strptime(info["pushedAt"][:10], "%Y-%m-%d")
        date_str = dt.strftime("%b %Y")
        for suf in (".svg", "-dark.svg"):
            path = f"{base}{suf}"
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                txt = f.read()
            txt = re.sub(r"★ \d+ · [A-Za-z]{3} \d{4}", f"★ {stars} · {date_str}", txt)
            with open(path, "w", encoding="utf-8") as f:
                f.write(txt)

    for path in ("scene-signal.svg", "scene-signal-dark.svg", "scene-signal-m.svg", "scene-signal-m-dark.svg"):
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        txt = re.sub(r'(<text[^>]*>)\d+\+?(</text><text[^>]*>CONTRIBUTIONS</text>)', rf'\g<1>{total_contribs}\g<2>', txt)
        txt = re.sub(r'(<text[^>]*>)\d+(</text><text[^>]*>PUBLIC REPOS</text>)', rf'\g<1>{repo_count}\g<2>', txt)
        txt = re.sub(r'(<text[^>]*>)\d+(</text><text[^>]*>STARS EARNED</text>)', rf'\g<1>{total_stars}\g<2>', txt)
        with open(path, "w", encoding="utf-8") as f:
            f.write(txt)


if __name__ == "__main__":
    main()
