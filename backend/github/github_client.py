# backend/github/github_client.py

import requests
import base64

GITHUB_API_BASE = "https://api.github.com"


class GitHubClient:

    def __init__(self, token: str = None):
        self.headers = {"Accept": "application/vnd.github+json"}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def get_user_repos(self, username: str):
        url = f"{GITHUB_API_BASE}/users/{username}/repos"
        params = {"sort": "updated", "per_page": 20}
        resp = requests.get(url, headers=self.headers, params=params)
        resp.raise_for_status()

        repos = resp.json()
        return [
            {
                "name": r["name"],
                "full_name": r["full_name"],
                "description": r.get("description"),
                "language": r.get("language"),
                "stars": r.get("stargazers_count"),
                "url": r["html_url"],
            }
            for r in repos
            if not r.get("fork")  # skip forked repos, usually not original work
        ]

    def get_readme(self, full_name: str) -> str:
        url = f"{GITHUB_API_BASE}/repos/{full_name}/readme"
        resp = requests.get(url, headers=self.headers)

        if resp.status_code != 200:
            return ""

        content = resp.json().get("content", "")
        try:
            return base64.b64decode(content).decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def get_repo_tree(self, full_name: str, max_files: int = 40) -> list:
        # gets default branch first
        repo_url = f"{GITHUB_API_BASE}/repos/{full_name}"
        repo_resp = requests.get(repo_url, headers=self.headers)
        repo_resp.raise_for_status()
        default_branch = repo_resp.json().get("default_branch", "main")

        tree_url = f"{GITHUB_API_BASE}/repos/{full_name}/git/trees/{default_branch}?recursive=1"
        tree_resp = requests.get(tree_url, headers=self.headers)

        if tree_resp.status_code != 200:
            return []

        tree = tree_resp.json().get("tree", [])
        paths = [item["path"] for item in tree if item["type"] == "blob"]
        return paths[:max_files]

    def get_file_content(self, full_name: str, path: str) -> str:
        url = f"{GITHUB_API_BASE}/repos/{full_name}/contents/{path}"
        resp = requests.get(url, headers=self.headers)

        if resp.status_code != 200:
            return ""

        content = resp.json().get("content", "")
        try:
            return base64.b64decode(content).decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def build_repo_context(self, full_name: str) -> dict:
        readme = self.get_readme(full_name)
        file_tree = self.get_repo_tree(full_name)

        # detect tech stack from common manifest files present in the tree
        tech_hints = []
        manifest_files = {
            "requirements.txt": "Python",
            "package.json": "Node.js/JS",
            "pom.xml": "Java/Maven",
            "build.gradle": "Java/Gradle",
            "Cargo.toml": "Rust",
            "go.mod": "Go",
        }
        for fname, tech in manifest_files.items():
            if fname in file_tree:
                tech_hints.append(tech)

        return {
            "full_name": full_name,
            "readme": readme[:4000],  # cap size for token limits
            "file_tree": file_tree,
            "tech_hints": tech_hints,
        }