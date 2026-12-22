# upd-hf-space-sdk-action

GitHub Action that keeps the SDK version of a [Hugging Face Space](https://huggingface.co/spaces) up to date. It reads the latest Gradio release from [PyPI](https://pypi.org/project/gradio/) and bumps the version declared in your Space's `README.md` metadata.

## How it works

1. Fetches the latest stable Gradio version from the PyPI API.
2. Downloads the target Space's `README.md` and replaces the `sdk_version` value.
3. Uploads the updated `README.md` back to the Space via `huggingface_hub`.

If the Space is already on the latest version, no upload is performed.

## Inputs

| Input   | Required | Default                    | Description                                                  |
| ------- | -------- | -------------------------- | ------------------------------------------------------------ |
| `token` | yes      | —                          | Hugging Face access token with **write** access to the Space |
| `repo`  | no       | `${{ github.repository }}` | Hugging Face Space id, e.g. `worm-holes/my-space`            |

## Usage

### 1. Create a Hugging Face token

Create an access token with write permission on your Space at <https://huggingface.co/settings/tokens>, then add it as a repository secret (e.g. `HF_TOKEN`) under *Settings → Secrets and variables → Actions*.

### 2. Add a workflow

```yaml
name: Update Space SDK

on:
  schedule:
    - cron: '0 0 * * 0'    # every Sunday at 00:00 UTC
  workflow_dispatch:        # allow manual runs

jobs:
  update-sdk:
    runs-on: ubuntu-latest
    steps:
      - name: Update Space SDK to latest
        uses: worm-holes/upd-hf-space-sdk-action@main
        with:
          token: ${{ secrets.HF_TOKEN }}
          repo: worm-holes/my-space
```

### Space id matches the GitHub repository

When the Space id is the same as the calling GitHub repository, `repo` can be omitted:

```yaml
- uses: worm-holes/upd-hf-space-sdk-action@main
  with:
    token: ${{ secrets.HF_TOKEN }}
```

## Requirements

- The Space must declare `sdk_version` in its `README.md` front matter (Spaces created from the default templates do).
- The token must have write access to the Space.
- The job must run on a Linux runner (e.g. `ubuntu-latest`); no Docker build is required.

## Development

```bash
pip install -r requirements.txt
python update.py --token <HF_TOKEN> --repo <owner/space>
```

The action is a [composite action](action.yml): it sets up Python 3.12 on the runner, installs the dependencies from `requirements.txt`, and runs `update.py` directly — no Docker image build is involved.

## License

[Apache License 2.0](LICENSE)
