from smart_ticket.ai.ollama_client import embed_texts
 
BATCH = 16
 
def embed_many(texts):
    vectors = []
    for i in range(0, len(texts), BATCH):
        vectors.extend(embed_texts(texts[i:i + BATCH]))
    return vectors
 
def embed_one(text):
    return embed_texts([text])[0]
