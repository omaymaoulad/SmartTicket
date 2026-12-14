import re
 
 
def chunk_text(text, max_chars=1500, overlap=200):
    """Découpe par paragraphes ; une procédure courte reste d'un seul bloc."""
    paragraphs = [x.strip() for x in re.split(r"\n\s*\n", text or "") if x.strip()]
    chunks, current = [], ""
    for para in paragraphs:
        if len(para) > max_chars:                       # paragraphe géant : fenêtre glissante
            if current:
                chunks.append(current)
                current = ""
            step = max_chars - overlap
            for i in range(0, len(para), step):
                chunks.append(para[i:i + max_chars])
            continue
        if len(current) + len(para) + 2 <= max_chars:
            current = (current + "\n\n" + para) if current else para
        else:
            chunks.append(current)
            tail = current[-overlap:] if overlap else ""
            current = (tail + "\n\n" + para).strip()
    if current:
        chunks.append(current)
    return chunks
