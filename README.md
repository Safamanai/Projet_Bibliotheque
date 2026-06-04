# 📚 Bibliothèque Numérique

Application Flask de gestion de bibliothèque avec chatbot IA (Claude).

## Structure du projet

```
bibliotheque/
├── app.py              ← Application Flask principale
├── db.py               ← Accès base de données MySQL
├── config.py           ← Configuration (clés, BDD, ports)
├── requirements.txt    ← Dépendances Python
├── schema.sql          ← Schéma et données d'exemple
├── templates/          ← Pages HTML (Jinja2)
│   ├── index.html      ← Catalogue des livres
│   ├── auteurs.html    ← Page des auteurs
│   ├── chat.html       ← Chatbot IA
│   └── dashboard.html  ← Tableau de bord
└── static/             ← Fichiers statiques
    ├── style.css       ← Design system complet
    └── script.js       ← CRUD catalogue
```

## Installation

```bash
# 1. Cloner et entrer dans le dossier
cd bibliotheque

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Créer la base de données MySQL
mysql -u root -p < schema.sql

# 5. Configurer les variables d'environnement (optionnel)
export ANTHROPIC_API_KEY="sk-ant-..."   # Pour le chatbot IA
export DB_PASSWORD="votre_mdp"          # Si MySQL a un mot de passe

# 6. Lancer l'application
python app.py
```

L'application est accessible sur http://localhost:5000

## Chatbot IA

Sans `ANTHROPIC_API_KEY` → recherche par mots-clés simple (fonctionnel).  
Avec `ANTHROPIC_API_KEY` → Claude lit le catalogue en temps réel et répond en langage naturel.

## Pages

| URL          | Description                              |
|--------------|------------------------------------------|
| `/`          | Catalogue CRUD (ajout, édition, suppression) |
| `/auteurs`   | Cartes auteurs avec stats et liste livres |
| `/chat`      | Chatbot IA bibliothécaire                |
| `/dashboard` | KPIs, graphiques, livres récents         |
