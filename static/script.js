/* ══════════════════════════════════
   CATALOGUE — script.js
   CRUD complet : affichage, filtres,
   ajout, édition, suppression
══════════════════════════════════ */

let allLivres = [];
let activeStatut = "";

// ── Chargement ──────────────────────────────────────────
async function loadLivres() {
  try {
    const res  = await fetch("/api/livres");
    allLivres  = await res.json();
    applyFilters();
  } catch {
    document.getElementById("livres-body").innerHTML =
      '<tr><td colspan="8" class="loading">Erreur de chargement du catalogue.</td></tr>';
  }
}

// ── Filtres & Recherche ──────────────────────────────────
function setFilter(btn) {
  document.querySelectorAll(".filter-tab").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  activeStatut = btn.dataset.statut || "";
  applyFilters();
}

function applyFilters() {
  const q = (document.getElementById("search-input")?.value || "").toLowerCase();
  let list = allLivres;

  if (q) {
    list = list.filter(l =>
      l.titre.toLowerCase().includes(q) ||
      l.auteur.toLowerCase().includes(q) ||
      (l.categorie || "").toLowerCase().includes(q)
    );
  }
  if (activeStatut) {
    list = list.filter(l => l.statut === activeStatut);
  }

  renderTable(list);
  renderStats(list);
}

function renderStats(list) {
  const bar = document.getElementById("stats-bar");
  if (!bar) return;
  const dispo = list.filter(l => l.statut === "disponible").length;
  const emp   = list.filter(l => l.statut === "emprunté").length;
  const res   = list.filter(l => l.statut === "réservé").length;
  bar.innerHTML = `
    <div class="stat-card"><strong>${list.length}</strong> livre${list.length > 1 ? "s" : ""}</div>
    <div class="stat-card"><strong>${dispo}</strong> disponible${dispo > 1 ? "s" : ""}</div>
    <div class="stat-card"><strong>${emp}</strong> emprunté${emp > 1 ? "s" : ""}</div>
    <div class="stat-card"><strong>${res}</strong> réservé${res > 1 ? "s" : ""}</div>
  `;
}

function renderTable(list) {
  const tbody = document.getElementById("livres-body");
  if (!list.length) {
    tbody.innerHTML = '<tr><td colspan="8" class="loading">Aucun livre trouvé.</td></tr>';
    return;
  }
  const badgeClass = {
    "disponible": "badge-disponible",
    "emprunté":   "badge-emprunté",
    "réservé":    "badge-réservé",
  };

  tbody.innerHTML = list.map(l => `
    <tr>
      <td>#${l.id_livre}</td>
      <td><strong>${esc(l.titre)}</strong></td>
      <td>${esc(l.auteur)}</td>
      <td><span class="cat-chip">${esc(l.categorie || "—")}</span></td>
      <td style="font-family:var(--ff-mono);font-size:.82rem">${l.annee_publication || "—"}</td>
      <td style="text-align:center;font-weight:600">${l.quantite_disponible}</td>
      <td><span class="badge ${badgeClass[l.statut] || ""}">${esc(l.statut)}</span></td>
      <td>
        <div style="display:flex;gap:.4rem">
          <button class="btn-icon edit" title="Modifier" onclick="openModal(${l.id_livre})">✏️</button>
          <button class="btn-icon del"  title="Supprimer" onclick="deleteLivre(${l.id_livre},'${esc(l.titre)}')">🗑️</button>
        </div>
      </td>
    </tr>
  `).join("");
}

// ── Modal ────────────────────────────────────────────────
function openModal(id = null) {
  document.getElementById("modal-title").textContent = id ? "Modifier le livre" : "Ajouter un livre";
  document.getElementById("form-id").value = id || "";

  if (id) {
    const l = allLivres.find(x => x.id_livre === id);
    if (l) {
      document.getElementById("form-titre").value    = l.titre;
      document.getElementById("form-auteur").value   = l.auteur;
      document.getElementById("form-categorie").value= l.categorie || "Roman";
      document.getElementById("form-annee").value    = l.annee_publication || "";
      document.getElementById("form-quantite").value = l.quantite_disponible;
      document.getElementById("form-statut").value   = l.statut;
    }
  } else {
    document.getElementById("livre-form").reset();
    document.getElementById("form-quantite").value = 1;
  }

  document.getElementById("modal-overlay").classList.add("open");
}

function closeModal(e) {
  if (!e || e.target === document.getElementById("modal-overlay")) {
    document.getElementById("modal-overlay").classList.remove("open");
  }
}

document.addEventListener("keydown", e => {
  if (e.key === "Escape") closeModal();
});

// ── Sauvegarde ───────────────────────────────────────────
async function saveLivre(e) {
  e.preventDefault();
  const id = document.getElementById("form-id").value;
  const body = {
    titre:               document.getElementById("form-titre").value.trim(),
    auteur:              document.getElementById("form-auteur").value.trim(),
    categorie:           document.getElementById("form-categorie").value,
    annee_publication:   parseInt(document.getElementById("form-annee").value) || null,
    quantite_disponible: parseInt(document.getElementById("form-quantite").value) || 0,
    statut:              document.getElementById("form-statut").value,
  };

  const url    = id ? `/api/livres/${id}` : "/api/livres";
  const method = id ? "PUT" : "POST";

  try {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error("Erreur serveur");
    const saved = await res.json();

    if (id) {
      const idx = allLivres.findIndex(l => l.id_livre === parseInt(id));
      if (idx !== -1) allLivres[idx] = saved;
    } else {
      allLivres.unshift(saved);
    }

    closeModal();
    applyFilters();
    showToast(id ? "✅ Livre modifié" : "✅ Livre ajouté");
  } catch {
    showToast("❌ Erreur lors de l'enregistrement", true);
  }
}

// ── Suppression ───────────────────────────────────────────
async function deleteLivre(id, titre) {
  if (!confirm(`Supprimer « ${titre} » ? Cette action est irréversible.`)) return;
  try {
    const res = await fetch(`/api/livres/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error();
    allLivres = allLivres.filter(l => l.id_livre !== id);
    applyFilters();
    showToast("🗑️ Livre supprimé");
  } catch {
    showToast("❌ Erreur lors de la suppression", true);
  }
}

// ── Toast ────────────────────────────────────────────────
function showToast(msg, isError = false) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.style.background = isError ? "var(--rouge)" : "var(--ink)";
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3000);
}

function esc(s) {
  return String(s || "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// ── Init ─────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("livres-body")) loadLivres();
});
