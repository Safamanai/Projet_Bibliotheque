from flask import Flask, render_template, request, jsonify
import anthropic
from config import SECRET_KEY, DEBUG, PORT, ANTHROPIC_API_KEY
from db import *

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Client Anthropic (initialisé une seule fois)
_ai_client = None

def get_ai_client():
    global _ai_client
    if _ai_client is None and ANTHROPIC_API_KEY:
        _ai_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _ai_client


# ───────── PAGES ─────────
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/auteurs")
def auteurs():
    return render_template("auteurs.html")

@app.route("/chat")
def chat():
    return render_template("chat.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ───────── LIVRES API ─────────
@app.route("/api/livres")
def livres():
    return jsonify(get_all_livres())

@app.route("/api/livres", methods=["POST"])
def add_livre():
    data = request.json
    new_id = create_livre(
        data["titre"],
        data["auteur"],
        data.get("categorie", "Roman"),
        data.get("annee_publication"),
        data.get("quantite_disponible", 1),
        data.get("statut", "disponible"),
    )
    return jsonify(get_livre_by_id(new_id)), 201

@app.route("/api/livres/<int:id>", methods=["PUT"])
def edit_livre(id):
    data = request.json
    update_livre(
        id,
        data["titre"],
        data["auteur"],
        data["categorie"],
        data["annee_publication"],
        data["quantite_disponible"],
        data["statut"],
    )
    return jsonify(get_livre_by_id(id))

@app.route("/api/livres/<int:id>", methods=["DELETE"])
def delete_livre_api(id):
    delete_livre(id)
    return jsonify({"message": "deleted"})


# ───────── AUTEURS API ─────────
@app.route("/api/auteurs")
def api_auteurs():
    return jsonify(get_all_auteurs())


# ───────── CHATBOT IA (Claude) ─────────
@app.route("/api/chat", methods=["POST"])
def chat_api():
    data    = request.json
    msg     = data.get("message", "").strip()
    history = data.get("history", [])   # [{role, content}, ...]

    if not msg:
        return jsonify({"error": "Message vide."}), 400

    # ── Récupérer le contexte de la bibliothèque ─────────────
    try:
        livres_db = get_all_livres()
    except Exception as e:
        return jsonify({"error": f"Impossible de lire la base de données : {e}"}), 500

    catalogue_txt = "\n".join(
        f"- ID:{l['id_livre']} | Titre: {l['titre']} | Auteur: {l['auteur']} "
        f"| Catégorie: {l.get('categorie','?')} | Année: {l.get('annee_publication','?')} "
        f"| Qté: {l.get('quantite_disponible',0)} | Statut: {l['statut']}"
        for l in livres_db
    )

    system_prompt = f"""Tu es un assistant bibliothécaire virtuel francophone, attentionné et cultivé.
Tu aides les usagers à trouver des livres, vérifier leur disponibilité, et naviguer dans le catalogue.

Voici le catalogue complet de la bibliothèque (mis à jour en temps réel) :
{catalogue_txt}

Règles :
- Réponds toujours en français, avec un ton chaleureux et professionnel.
- Si on te demande si un livre est disponible, cherche-le dans le catalogue et indique son statut exact.
- Si on te demande des recommandations, propose des livres du catalogue en priorité.
- Tu peux faire des recherches par titre, auteur, catégorie ou statut.
- Utilise le Markdown (gras, listes, etc.) pour structurer tes réponses.
- Si un livre n'est pas dans le catalogue, dis-le honnêtement.
- Ne dis jamais que tu n'as pas accès au catalogue — tu l'as en entier ci-dessus.
"""

    # ── Construire l'historique multi-tour ──────────────────
    messages = []
    for h in history[-10:]:  # 10 derniers tours max
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": msg})

    # ── Appel à l'API Claude ─────────────────────────────────
    client = get_ai_client()
    if not client:
        # Fallback basique sans IA
        results = [
            l for l in livres_db
            if msg.lower() in l["titre"].lower()
            or msg.lower() in l["auteur"].lower()
            or msg.lower() in (l.get("categorie") or "").lower()
        ]
        if "disponible" in msg.lower():
            results = [l for l in livres_db if l["statut"] == "disponible"]
        if "emprunté" in msg.lower():
            results = [l for l in livres_db if l["statut"] == "emprunté"]

        if results:
            reply = "**Livres trouvés :**\n" + "\n".join(
                f"- 📚 **{l['titre']}** — {l['auteur']} *(statut : {l['statut']})*"
                for l in results
            )
        else:
            reply = "Aucun livre correspondant à votre recherche n'a été trouvé dans notre catalogue.\n\n> ⚠️ *Configurez `ANTHROPIC_API_KEY` pour activer l'assistant IA complet.*"
        return jsonify({"reply": reply})

    try:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            system=system_prompt,
            messages=messages,
        )
        reply = response.content[0].text
        return jsonify({"reply": reply})
    except anthropic.AuthenticationError:
        return jsonify({"error": "Clé API Anthropic invalide. Vérifiez ANTHROPIC_API_KEY."}), 500
    except Exception as e:
        return jsonify({"error": f"Erreur IA : {str(e)}"}), 500


# ───────── SANTÉ ─────────
@app.route("/api/health")
def health():
    db_ok = False
    try:
        get_dashboard_stats()
        db_ok = True
    except Exception:
        pass
    return jsonify({
        "api_key_set":  bool(ANTHROPIC_API_KEY),
        "db_connected": db_ok,
    })


# ───────── DASHBOARD ─────────
@app.route("/api/dashboard/stats")
def stats():
    return jsonify(get_dashboard_stats())

@app.route("/api/dashboard/charts")
def charts():
    return jsonify(get_chart_data())


if __name__ == "__main__":
    app.run(debug=DEBUG, port=PORT)
