import argparse
import re
from pathlib import Path
from urllib.parse import urlparse


def main():
    parser = argparse.ArgumentParser(description="Create a course submission file")
    parser.add_argument("--module", type=int, choices=(3, 4), default=3)
    for name in ("name", "last-name", "email", "repo", "video"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    for name in (args.name, args.last_name):
        if not re.fullmatch(r"[A-Za-z][A-Za-z-]*", name):
            parser.error("First and last names must contain only Latin letters and hyphens.")
    if not re.fullmatch(r"[^\s@]+@epam\.com", args.email, flags=re.IGNORECASE):
        parser.error("An email address in the epam.com domain is required.")
    for url in (args.repo, args.video):
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname or re.search(r"\s", url):
            parser.error("Provide valid HTTPS links for the repository and video.")
    directory = Path(__file__).resolve().parents[1] / "submission"
    directory.mkdir(exist_ok=True)
    prefix = "Module_4_Advanced_RAG" if args.module == 4 else "Module_3_RAG"
    target = directory / f"{prefix}_{args.name}_{args.last_name}.txt"
    # Avoid silently replacing an already reviewed submission.
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(f"{args.email}\n{args.repo}\n{args.video}\n")
    print(target)


if __name__ == "__main__":
    main()
