
# Price Meerkat API

Una piccola API realizzata con FastAPI per gestire prodotti, supermercati e prezzi dei prodotti nei diversi supermercati.

---

## Obiettivo del Progetto

Questa repo è stata creata a scopo **di apprendimento**. L'obiettivo principale era quello di costruire la mia prima api, imparare nuove tecnologie e capire come funziona il codice "sotto il cofano".

Essendo quindi un progetto di apprendimento potrebbe contenere aree di miglioramento, refactoring in corso o funzionalità parziali. Tutti i suggerimenti sono sempre ben accetti.

## Tecnologie Utilizzate

* **Linguaggio principale:** Python (Versione 3.12)
* **Framework/Libreria Backend:** FastAPI. | Usato per creare l’API REST. Ho utilizzato anche Pydantic per la validazione degli schemi, SQLAlchemy Async per l’accesso al database e Uvicorn come server ASGI
* **Database:** PostgreSQL |
Ho scelto postgresql+asyncpg, quindi PostgreSQL con driver asincrono asyncpg. Le migrazioni sono gestite con Alembic.

## Struttura del Progetto

```text
price_meerkat_api/
├── migrations/                     # Migrazioni database gestite con Alembic
├── src/                            # Codice sorgente principale dell'applicazione
│   ├── product_listings/           # Modulo per l'associazione prodotti-supermercati e prezzi
│   │   ├── __init__.py
│   │   ├── crud.py                 # Operazioni CRUD asincrone sul database
│   │   ├── models.py               # Modelli SQLAlchemy
│   │   ├── routers.py              # Endpoint REST
│   │   ├── schemas.py              # Schemi di validazione Pydantic
│   │   └── unit_of_measurement.py
│   ├── products/                   # Modulo per la gestione dei prodotti
│   │   ├── __init__.py
│   │   ├── crud.py
│   │   ├── models.py
│   │   ├── routers.py
│   │   └── schemas.py
│   ├── supermarkets/               # Modulo per la gestione dei supermercati
│   │   ├── __init__.py
│   │   ├── crud.py
│   │   ├── models.py
│   │   ├── routers.py
│   │   └── schemas.py
│   ├── __init__.py
│   ├── config.py                   # Configurazione e variabili d'ambiente
│   ├── database.py                 # Connessione e sessione SQLAlchemy Async
│   ├── main.py                     # Entry point dell'applicazione FastAPI
│   ├── schemas.py                  # Schemi Pydantic condivisi
│   └── security.py                 # Autenticazione e gestione X-API-Key
├── .gitignore
├── README.md
├── alembic.ini                     # File di configurazione di Alembic
└── requirements.txt       
```
## Obiettivi raggiunti

1. **Progettazione di una REST API:** ho imparato a strutturare endpoint per gestire risorse come prodotti, supermercati e associazioni tra prodotti e supermercati, usando i metodi HTTP come GET, POST, PATCH e DELETE.
2. **Organizzazione di un progetto FastAPI:** ho studiato e scelto il tipo di architettura che ritenevo più adatto per la scalabilità, approfondito la separazione del codice in router, modelli, schemi Pydantic, funzioni CRUD, configurazione e gestione della sicurezza.
3. **Integrazione con un database relazionale:** ho configurato PostgreSQL con SQLAlchemy Async, definendo tabelle, relazioni, vincoli e operazioni asincrone sul database.
4. **Gestione delle migrazioni:** ho utilizzato Alembic per creare migrazioni e mantenere lo schema del database versionato e aggiornabile.
5. **Sicurezza tramite API key:** ho implementato una protezione degli endpoint usando un header X-API-Key.

## Funzionalità Principali

* **Gestione dei prodotti:** creare, leggere, modificare ed eliminare prodotti.
* **Gestione dei supermercati:** creare, leggere, modificare ed eliminare supermercati.
* **Associazione prodotti-supermercati:** associare un prodotto a un supermercato specificando prezzo, quantità, unità di misura ed eventuale sconto.
* **Consultazione dei dettagli prodotto:** recuperare i prodotti con i relativi dettagli nei supermercati associati.

