import requests, json, sys

def create_repo(token, name, private=False):
    url = "https://api.github.com/user/repos"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    data = {"name": name, "private": private}
    resp = requests.post(url, headers=headers, data=json.dumps(data))
    if resp.status_code >= 200 and resp.status_code < 300:
        print("Repo created:", resp.json().get('html_url'))
    else:
        print("Failed to create repo:", resp.status_code, resp.text, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: create_repo.py <token>", file=sys.stderr)
        sys.exit(1)
    token = sys.argv[1]
    create_repo(token, "subdomain-recon", private=False)
