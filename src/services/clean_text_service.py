from bs4 import BeautifulSoup
import html


def clean_description(raw: str) -> str:
    if not raw:
        return ""
    decoded = html.unescape(raw)

    soup = BeautifulSoup(decoded, "html.parser")
    text = soup.get_text(separator=" ")

    return " ".join(text.split())