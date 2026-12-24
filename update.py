import os
import re
import argparse
import requests
from huggingface_hub import upload_file

ENDPOINT = "https://huggingface.co/spaces"


def latest_ver(package: str = "gradio"):
    response = requests.get(f"https://pypi.org/pypi/{package}/json")
    response.raise_for_status()
    return response.json()["info"]["version"]


def upd_md(repo, version, token=None, output="README.md"):
    url = f"{ENDPOINT}/{repo}/raw/main/README.md"
    response = requests.get(url)
    if response.status_code == 401 and token:
        response = requests.get(url, headers={"Authorization": f"Bearer {token}"})

    response.raise_for_status()
    text = response.text.replace("\r\n", "\n").replace("\r", "\n")
    pattern = re.compile(r"(?m)^(\s*sdk_version\s*:\s*)(?:[^\n]+)")
    updated, count = pattern.subn(rf"\g<1>{version}", text, count=1)
    if count == 0:
        raise ValueError(f"sdk_version not found in README for {repo}")

    if updated == text:
        print(f"No changes made to README for {repo}.")
        return None

    with open(output, "w", encoding="utf-8") as f:
        f.write(updated)

    return output


def upd_sdk(token, repo):
    late_ver = latest_ver()
    if not late_ver:
        print("Could not determine the latest SDK version, nothing to update.")
        return

    print(f"Latest SDK version: {late_ver}")
    readme = upd_md(repo, late_ver, token)
    if not readme:
        print(f"{repo} is already on SDK version {late_ver}, nothing to update.")
        return

    msg = upload_file(
        path_or_fileobj=readme,
        path_in_repo="README.md",
        repo_id=repo,
        repo_type="space",
        token=token,
    )
    print(f"Updated {repo} to SDK version {late_ver}: {msg}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Update HuggingFace Space SDK version")
    parser.add_argument(
        "--token",
        required=False,
        default=os.getenv("HF_TOKEN"),
        help="Your HuggingFace Access Token (or set HF_TOKEN)",
    )
    parser.add_argument(
        "--repo",
        required=False,
        default=os.getenv("GITHUB_REPOSITORY"),
        help="Your HuggingFace Repo Name",
    )
    args = parser.parse_args()
    if not args.token:
        parser.error("--token is required (or set the HF_TOKEN environment variable)")

    upd_sdk(args.token, args.repo)
