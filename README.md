# Smart Ticket

Smart Ticket étend ERPNext/Frappe avec la classification des tickets,
l'affectation automatique, l'assistant IA/RAG, le tableau de bord, la base de
connaissances et le portail demandeur.

## Prérequis

- Frappe et ERPNext version 16
- Python pris en charge par Frappe
- Ollama avec les modèles configurés dans Ticket Settings
- ChromaDB

## Installation

```bash
cd frappe-bench
bench get-app /workspace/development/frappe-bench/apps/smart_ticket
bench --site development.localhost install-app smart_ticket
bench --site development.localhost migrate
bench build --app smart_ticket
bench --site development.localhost clear-cache
```

## Ollama

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
ollama serve
```

Configurez l'URL Ollama dans **Smart Ticket > Paramètres > Paramètres IA**.

## Données de démonstration

```bash
bench --site development.localhost execute smart_ticket.setup.seed.run
bench --site development.localhost execute smart_ticket.setup.demo_tickets.run --kwargs "{'count': 40}"
bench --site development.localhost execute smart_ticket.ai.indexer.reindex_knowledge
bench --site development.localhost set-password demandeur@example.com Test@12345
bench --site development.localhost set-password agent@example.com Test@12345
bench --site development.localhost set-password manager@example.com Test@12345
```

Les mots de passe ci-dessus sont réservés aux démonstrations locales.

## Mise en route

```bash
bench start
```

## Tests et évaluation

```bash
bench --site development.localhost run-tests --app smart_ticket
bench --site development.localhost execute smart_ticket.ai.evaluate.recall_at_k
bench --site development.localhost execute smart_ticket.ai.evaluate.classification_accuracy
bench --site development.localhost execute smart_ticket.ai.evaluate.latency --kwargs "{'n': 5}"
```

## Sauvegarde

```bash
bench --site development.localhost backup --with-files
```

L'index est dans `sites/development.localhost/private/smart_ticket_chroma`.

## Licence

MIT
