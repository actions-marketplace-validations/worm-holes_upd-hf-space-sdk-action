import os
import re
import argparse
import requests
from huggingface_hub import upload_file

ENDPOINT = "https://huggingface.co/spaces"


def latest_ver(repo: str = "gradio/default"):
    response = requests.get(f"{ENDPOINT}/{repo}/blob/main/README.md")
    response.raise_for_status()
    content = response.text.replace("\n", "")
    match = re.search(r"(?<=<code>).*?(?=</code>)", content)
    return match.group(0) if match else None


def upd_md(repo, version, output="../README.md"):
    response = requests.get(f"{ENDPOINT}/{repo}/raw/main/README.md")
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
    if late_ver:
        readme = upd_md(repo, late_ver)
        if readme:
            msg = upload_file(
                path_or_fileobj=readme,
                path_in_repo="README.md",
                repo_id=repo,
                repo_type="space",
                token=token,
            )
            print(f"{msg}")

    else:
        print("No need to update gradio!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reset restart HuggingFace space")
    parser.add_argument("--token", required=True, help="Your HuggingFace Access Token")
    parser.add_argument(
        "--repo",
        required=False,
        default=os.getenv("GITHUB_REPOSITORY"),
        help="Your HuggingFace Repo Name",
    )
    args = parser.parse_args()
    upd_sdk(args.token, args.repo)
