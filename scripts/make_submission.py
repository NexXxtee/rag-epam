import argparse
import re
from pathlib import Path
from urllib.parse import urlparse


def main():
    parser = argparse.ArgumentParser(description="Создать файл сдачи Module_3_RAG")
    for name in ("name", "last-name", "email", "repo", "video"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    for name in (args.name, args.last_name):
        if not re.fullmatch(r"[A-Za-z][A-Za-z-]*", name):
            parser.error("Имя и фамилия должны содержать только латинские буквы и дефисы.")
    if not re.fullmatch(r"[^\s@]+@epam\.com", args.email, flags=re.IGNORECASE):
        parser.error("Нужен email в домене epam.com.")
    for url in (args.repo, args.video):
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname or re.search(r"\s", url):
            parser.error("Укажите корректные HTTPS-ссылки на репозиторий и видео.")
    directory = Path(__file__).resolve().parents[1] / "submission"
    directory.mkdir(exist_ok=True)
    target = directory / f"Module_3_RAG_{args.name}_{args.last_name}.txt"
    # Avoid silently replacing an already reviewed submission.
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(f"{args.email}\n{args.repo}\n{args.video}\n")
    print(target)


if __name__ == "__main__":
    main()
