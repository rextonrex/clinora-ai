"""Small, inspectable keyword RAG index with document-level provenance."""
from collections import Counter
import math
import re
from pathlib import Path
from .contracts import Source

STOP = set("a an the is are what how does do it in on to of for by with me i this that and or please show give explain tell about can you".split())
def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w)>1]

def retrieve(question: str, directory: Path, limit: int = 3) -> list[Source]:
    query = set(tokens(question))
    if not query:
        return []
    chunks = []
    for file in sorted(directory.glob("*.md")):
        paragraphs = file.read_text(encoding="utf-8").split("\n\n")
        title = paragraphs[0].strip("# \n")
        for n, paragraph in enumerate(paragraphs[1:], start=1):
            paragraph = paragraph.strip()
            if paragraph:
                chunks.append((file, title, n, paragraph, Counter(tokens(paragraph+" "+title))))
    ranked = []
    for file, title, n, paragraph, words in chunks:
        score = sum((1+math.log(words[word])) * math.log(1+len(chunks)/(1+sum(word in c[4] for c in chunks)))
                    for word in query if word in words)
        # Require overlap with a meaningful keyword, not just generic question syntax.
        if score > 0:
            ranked.append(Source(f"KB-{file.stem[:2]}-{n}", title, paragraph, file.name, round(score, 3)))
    return sorted(ranked, key=lambda s: (-s.score, s.id))[:limit]
