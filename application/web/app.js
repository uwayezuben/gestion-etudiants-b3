/* =========================================================================
   GestÉtudiants B3 — Frontend minimaliste HTML/CSS/JS connecté à l'API Python
   ========================================================================= */

const state = {
  page: "dashboard",
  meta: { matricule_min: 1, matricule_max: 100, sexes: ["Masculin", "Féminin"] },
  search: "",
  studentFilterFiliere: "ALL",
  notesTab: "etudiant",
  notesStudentId: null,
  notesUeId: null,
  notesFilterFiliere: "ALL",
};

const content = document.getElementById("main-content");

const fmtNote = (v) => (v === null || v === undefined ? "—" : Number(v).toFixed(2).replace(".", ","));
const esc = (s) =>
  String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

async function api(url, options = {}) {
  const opts = { ...options };
  if (opts.body && typeof opts.body !== "string") {
    opts.headers = { "Content-Type": "application/json", ...(opts.headers || {}) };
    opts.body = JSON.stringify(opts.body);
  }
  const res = await fetch(url, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Erreur (${res.status})`);
  }
  return data;
}

function toast(message, kind = "ok") {
  const wrap = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${kind}`;
  el.textContent = message;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3400);
}

/* ---------- Modale réutilisable ---------- */
const backdrop = document.getElementById("modal-backdrop");
const modalTitle = document.getElementById("modal-title");
const modalBody = document.getElementById("modal-body");
const modalFooter = document.getElementById("modal-footer");

function closeModal() {
  backdrop.classList.add("hidden");
  modalBody.innerHTML = "";
  modalFooter.innerHTML = "";
}
document.getElementById("modal-close").addEventListener("click", closeModal);
backdrop.addEventListener("click", (e) => {
  if (e.target === backdrop) closeModal();
});

function openModal({ title, bodyEl, confirmLabel = "Enregistrer", danger = false, onConfirm }) {
  modalTitle.textContent = title;
  modalBody.innerHTML = "";
  modalBody.appendChild(bodyEl);
  modalFooter.innerHTML = "";

  const cancelBtn = document.createElement("button");
  cancelBtn.className = "btn btn-secondary";
  cancelBtn.textContent = "Annuler";
  cancelBtn.onclick = closeModal;

  const okBtn = document.createElement("button");
  okBtn.className = `btn ${danger ? "btn-danger-soft" : "btn-primary"}`;
  okBtn.textContent = confirmLabel;
  okBtn.onclick = onConfirm;

  modalFooter.append(cancelBtn, okBtn);
  backdrop.classList.remove("hidden");
}

function confirmAction({ title, message, confirmLabel = "Supprimer", onConfirm }) {
  const p = document.createElement("div");
  p.style.color = "var(--text-secondary)";
  p.style.fontSize = "13.5px";
  p.style.whiteSpace = "pre-line";
  p.textContent = message;
  openModal({
    title,
    bodyEl: p,
    confirmLabel,
    danger: true,
    onConfirm: async () => {
      try {
        await onConfirm();
        closeModal();
      } catch (err) {
        toast(err.message, "err");
      }
    },
  });
}

/* ---------- Validation stricte du matricule (1 à 100 inclus) ---------- */
function validateMatriculeClient(raw) {
  const text = String(raw ?? "").trim();
  if (!text) return "Le matricule est obligatoire.";
  if (text.startsWith("-")) return "Le matricule ne peut pas être négatif (1 à 100 inclus).";
  if (text.includes(".") || text.includes(",")) return "Le matricule ne peut pas être un nombre décimal (entier de 1 à 100).";
  if (!/^\d+$/.test(text)) return "Le matricule doit contenir uniquement des chiffres (1 à 100).";
  const num = Number(text);
  if (num === 0) return "Le matricule ne peut pas être égal à 0 (1 à 100 inclus).";
  if (num < 1 || num > 100) return `Le matricule doit être compris entre 1 et 100 inclus (saisi : ${num}).`;
  return null;
}

function statusBadge(status) {
  const cls =
    status === "Validée" || status === "Admis(e)"
      ? "ok"
      : status === "Non validée" || status === "Ajourné(e)"
      ? "err"
      : "warn";
  return `<span class="badge ${cls}">${esc(status)}</span>`;
}

function filiereBadge(code) {
  return `<span class="badge ${code === "IABD" ? "sage" : "beige"}">${esc(code)}</span>`;
}

/* ---------- Navigation ---------- */
document.querySelectorAll("#sidebar-nav .nav-item").forEach((btn) => {
  btn.addEventListener("click", () => navigate(btn.dataset.page));
});

function navigate(page) {
  state.page = page;
  document.querySelectorAll("#sidebar-nav .nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.page === page);
  });
  renderCurrentPage();
}

async function renderCurrentPage() {
  try {
    if (state.page === "dashboard") return await renderDashboard();
    if (state.page === "etudiants") return await renderEtudiants();
    if (state.page === "filieres") return await renderFilieres();
    if (state.page === "ues") return await renderUEs();
    if (state.page === "notes") return await renderNotes();
    if (state.page === "parametres") return await renderParametres();
  } catch (err) {
    content.innerHTML = `<div class="card"><p class="field-error">${esc(err.message)}</p></div>`;
  }
}

/* =========================================================================
   1. TABLEAU DE BORD
   ========================================================================= */
async function renderDashboard() {
  const stats = await api("/api/dashboard");
  const filMap = Object.fromEntries(stats.repartition_filieres.map((f) => [f.code, f.effectif]));
  const nbIabd = filMap.IABD ?? 0;
  const nbGl = filMap.GL ?? 0;
  const nbF = stats.repartition_sexe["Féminin"] ?? 0;
  const nbM = stats.repartition_sexe["Masculin"] ?? 0;
  const totalS = Math.max(nbF + nbM, 1);

  const ueBars = stats.stats_ues
    .map((u) => {
      const moy = u.moyenne_classe;
      const pct = moy === null ? 0 : Math.min(100, (moy / 20) * 100);
      const fillCls = moy !== null && moy < 10 ? "err" : "";
      return `
        <div class="progress-item">
          <div class="progress-head">
            <span><strong>${esc(u.intitule)}</strong> <span class="muted">(coeff. ${u.coefficient})</span></span>
            <span>${moy !== null ? `${fmtNote(moy)} / 20` : "—"}</span>
          </div>
          <div class="progress-track"><div class="progress-fill ${fillCls}" style="width:${pct}%"></div></div>
          <div class="progress-meta">Réussite : ${u.taux_reussite.toFixed(0)} % • ${u.nb_evalues}/${u.nb_total} évalué(s)</div>
        </div>
      `;
    })
    .join("");

  const topRows = stats.top_etudiants
    .map(
      (b) => `
      <tr>
        <td><strong>#${b.rang}</strong></td>
        <td>${b.matricule}</td>
        <td><strong>${esc(b.nom)}</strong></td>
        <td>${filiereBadge(b.code_filiere)}</td>
        <td class="num"><strong>${fmtNote(b.moyenne_generale)} / 20</strong></td>
        <td>${statusBadge(b.decision)}</td>
      </tr>`
    )
    .join("");

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Tableau de bord</h1>
        <p class="page-subtitle">Vue d'ensemble de la promotion Bachelor 3 — Filières IABD &amp; GL</p>
      </div>
      <div class="header-actions">
        <button class="btn btn-secondary" id="dash-go-notes">Saisir des notes</button>
        <button class="btn btn-primary" id="dash-go-etu">+ Nouvel étudiant</button>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">Total étudiants</span>
          <div class="kpi-icon sage">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
          </div>
        </div>
        <div class="kpi-value">${stats.nb_etudiants}</div>
        <div class="kpi-sub">Effectif global inscrit</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">Filière IABD</span>
          <div class="kpi-icon sage">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
          </div>
        </div>
        <div class="kpi-value">${nbIabd}</div>
        <div class="kpi-sub">IA et Big Data</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">Filière GL</span>
          <div class="kpi-icon beige">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
          </div>
        </div>
        <div class="kpi-value">${nbGl}</div>
        <div class="kpi-sub">Génie Logiciel</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">Unités d'enseignement</span>
          <div class="kpi-icon beige">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
          </div>
        </div>
        <div class="kpi-value">${stats.nb_ues}</div>
        <div class="kpi-sub">Communes aux deux filières</div>
      </div>
    </div>

    <div class="two-col">
      <div class="card">
        <h3 class="card-title">Performance par unité d'enseignement</h3>
        ${ueBars || '<div class="empty-state">Aucune UE enregistrée.</div>'}
      </div>
      <div class="card">
        <h3 class="card-title">Récapitulatif académique</h3>
        <div class="stat-pair">
          <div class="stat-tile sage">
            <div class="stat-tile-label">Moyenne promo</div>
            <div class="stat-tile-value">${stats.moyenne_generale !== null ? fmtNote(stats.moyenne_generale) : "—"}</div>
            <div class="stat-tile-sub">sur 20</div>
          </div>
          <div class="stat-tile beige">
            <div class="stat-tile-label">Taux de réussite</div>
            <div class="stat-tile-value">${stats.taux_reussite.toFixed(1).replace(".", ",")} %</div>
            <div class="stat-tile-sub">${stats.nb_admis}/${stats.nb_complets} complet(s)</div>
          </div>
        </div>
        <div class="progress-item">
          <div class="progress-head"><span>Féminin</span><span>${nbF} étudiante(s)</span></div>
          <div class="progress-track"><div class="progress-fill" style="width:${(nbF / totalS) * 100}%"></div></div>
        </div>
        <div class="progress-item">
          <div class="progress-head"><span>Masculin</span><span>${nbM} étudiant(s)</span></div>
          <div class="progress-track"><div class="progress-fill beige" style="width:${(nbM / totalS) * 100}%"></div></div>
        </div>
        <div class="muted" style="margin-top:16px">Règles actives : matricules 1 à 100 • barème /20 • 50 % CC / 50 % Examen</div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h3 class="card-title" style="margin:0">Meilleurs résultats actuels</h3>
        <button class="btn btn-secondary btn-sm" id="dash-go-classement">Voir tout le classement</button>
      </div>
      <div class="table-wrap">
        <table class="clean">
          <thead>
            <tr><th>Rang</th><th>Matricule</th><th>Étudiant</th><th>Filière</th><th class="num">Moyenne</th><th>Décision</th></tr>
          </thead>
          <tbody>${topRows || '<tr><td colspan="6" class="empty-state">Aucun résultat complet pour le moment.</td></tr>'}</tbody>
        </table>
      </div>
    </div>
  `;

  document.getElementById("dash-go-etu").onclick = () => navigate("etudiants");
  document.getElementById("dash-go-notes").onclick = () => {
    state.notesTab = "etudiant";
    navigate("notes");
  };
  document.getElementById("dash-go-classement").onclick = () => {
    state.notesTab = "classement";
    navigate("notes");
  };
}

/* =========================================================================
   2. ÉTUDIANTS
   ========================================================================= */
async function renderEtudiants() {
  const filieres = await api("/api/filieres");

  const filOptions = ['<option value="ALL">Toutes les filières</option>']
    .concat(filieres.map((f) => `<option value="${f.id_filiere}" ${String(f.id_filiere) === String(state.studentFilterFiliere) ? "selected" : ""}>${esc(f.code)}</option>`))
    .join("");

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Étudiants</h1>
        <p class="page-subtitle">Gestion des inscriptions — Matricules entiers uniques de 1 à 100 inclus</p>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btn-add-student">+ Ajouter un étudiant</button>
      </div>
    </div>

    <div class="card">
      <div class="toolbar">
        <div class="field grow">
          <label for="stu-search">Rechercher par nom ou matricule</label>
          <input id="stu-search" class="input" type="text" placeholder="Ex. Diallo ou 14" value="${esc(state.search)}" />
        </div>
        <div class="field" style="width:200px">
          <label for="stu-filter">Filtrer par filière</label>
          <select id="stu-filter" class="select">${filOptions}</select>
        </div>
        <div class="count-pill" id="stu-count"></div>
      </div>

      <div class="table-wrap">
        <table class="clean">
          <thead>
            <tr><th>Matricule</th><th>Nom complet</th><th>Sexe</th><th>Filière</th><th>Actions</th></tr>
          </thead>
          <tbody id="stu-tbody"></tbody>
        </table>
      </div>
    </div>
  `;

  async function loadRows() {
    const qs = new URLSearchParams();
    if (state.search.trim()) qs.set("q", state.search.trim());
    if (state.studentFilterFiliere !== "ALL") qs.set("id_filiere", state.studentFilterFiliere);
    const list = await api(`/api/etudiants?${qs.toString()}`);
    document.getElementById("stu-count").textContent = `${list.length} étudiant(s)`;
    const tbody = document.getElementById("stu-tbody");
    if (!list.length) {
      tbody.innerHTML = '<tr><td colspan="5" class="empty-state">Aucun étudiant ne correspond à votre recherche.</td></tr>';
      return;
    }
    tbody.innerHTML = list
      .map(
        (e) => `
        <tr>
          <td><span class="badge beige">${e.matricule}</span></td>
          <td><strong>${esc(e.nom)}</strong></td>
          <td>${esc(e.sexe)}</td>
          <td>${filiereBadge(e.code_filiere)}</td>
          <td class="actions-cell">
            <button class="icon-btn" title="Voir le bulletin" data-act="bul" data-id="${e.id_etudiant}">📄</button>
            <button class="icon-btn sage" title="Modifier" data-act="edit" data-id="${e.id_etudiant}">✎</button>
            <button class="icon-btn danger" title="Supprimer" data-act="del" data-id="${e.id_etudiant}">🗑</button>
          </td>
        </tr>`
      )
      .join("");

    tbody.querySelectorAll("button[data-act]").forEach((btn) => {
      const id = Number(btn.dataset.id);
      const etu = list.find((x) => x.id_etudiant === id);
      if (btn.dataset.act === "bul") {
        btn.onclick = () => {
          state.notesStudentId = id;
          state.notesTab = "etudiant";
          navigate("notes");
        };
      } else if (btn.dataset.act === "edit") {
        btn.onclick = () => openStudentModal(filieres, etu, loadRows);
      } else if (btn.dataset.act === "del") {
        btn.onclick = () =>
          confirmAction({
            title: "Supprimer l'étudiant ?",
            message: `Confirmez-vous la suppression de ${etu.nom} (matricule ${etu.matricule}) ?\nToutes ses notes associées seront également supprimées.`,
            onConfirm: async () => {
              await api(`/api/etudiants/${id}`, { method: "DELETE" });
              toast(`Étudiant « ${etu.nom} » supprimé.`);
              await loadRows();
            },
          });
      }
    });
  }

  document.getElementById("btn-add-student").onclick = () => openStudentModal(filieres, null, loadRows);
  document.getElementById("stu-search").oninput = (e) => {
    state.search = e.target.value;
    loadRows();
  };
  document.getElementById("stu-filter").onchange = (e) => {
    state.studentFilterFiliere = e.target.value;
    loadRows();
  };

  await loadRows();
}

function openStudentModal(filieres, etudiant, onSaved) {
  const isEdit = Boolean(etudiant);
  const wrap = document.createElement("div");
  wrap.style.display = "flex";
  wrap.style.flexDirection = "column";
  wrap.style.gap = "14px";
  wrap.innerHTML = `
    <div class="field">
      <label for="m-mat">Matricule (1 à 100) *</label>
      <input id="m-mat" class="input" type="text" inputmode="numeric" placeholder="Ex. 15" value="${isEdit ? etudiant.matricule : ""}" />
      <div class="field-help">Entier unique compris entre 1 et 100 inclus</div>
      <div class="field-error" id="m-mat-err" style="display:none"></div>
    </div>
    <div class="field">
      <label for="m-nom">Nom complet *</label>
      <input id="m-nom" class="input" type="text" placeholder="Ex. Amina Diallo" value="${isEdit ? esc(etudiant.nom) : ""}" />
      <div class="field-error" id="m-nom-err" style="display:none"></div>
    </div>
    <div class="field">
      <label for="m-sexe">Sexe *</label>
      <select id="m-sexe" class="select">
        ${state.meta.sexes.map((s) => `<option value="${s}" ${isEdit && etudiant.sexe === s ? "selected" : ""}>${s}</option>`).join("")}
      </select>
    </div>
    <div class="field">
      <label for="m-fil">Filière *</label>
      <select id="m-fil" class="select">
        ${filieres.map((f) => `<option value="${f.id_filiere}" ${isEdit && etudiant.id_filiere === f.id_filiere ? "selected" : ""}>${esc(f.code)} — ${esc(f.libelle)}</option>`).join("")}
      </select>
    </div>
    <div class="field-error" id="m-gen-err" style="display:none"></div>
  `;

  const matInput = wrap.querySelector("#m-mat");
  const matErr = wrap.querySelector("#m-mat-err");
  const nomInput = wrap.querySelector("#m-nom");
  const nomErr = wrap.querySelector("#m-nom-err");
  const genErr = wrap.querySelector("#m-gen-err");

  matInput.oninput = () => {
    const err = matInput.value.trim() ? validateMatriculeClient(matInput.value) : null;
    matInput.classList.toggle("invalid", Boolean(err));
    matErr.style.display = err ? "block" : "none";
    matErr.textContent = err || "";
  };

  openModal({
    title: isEdit ? "Modifier l'étudiant" : "Ajouter un étudiant",
    bodyEl: wrap,
    confirmLabel: isEdit ? "Mettre à jour" : "Enregistrer",
    onConfirm: async () => {
      genErr.style.display = "none";
      nomErr.style.display = "none";

      const mError = validateMatriculeClient(matInput.value);
      if (mError) {
        matInput.classList.add("invalid");
        matErr.textContent = mError;
        matErr.style.display = "block";
        return;
      }

      const nom = nomInput.value.trim();
      if (nom.length < 2) {
        nomErr.textContent = "Veuillez saisir le nom complet (au moins 2 caractères).";
        nomErr.style.display = "block";
        return;
      }

      const payload = {
        matricule: matInput.value.trim(),
        nom,
        sexe: wrap.querySelector("#m-sexe").value,
        id_filiere: Number(wrap.querySelector("#m-fil").value),
      };

      try {
        if (isEdit) {
          await api(`/api/etudiants/${etudiant.id_etudiant}`, { method: "PUT", body: payload });
          toast(`Étudiant « ${nom} » (matricule ${payload.matricule}) mis à jour.`);
        } else {
          await api("/api/etudiants", { method: "POST", body: payload });
          toast(`Étudiant « ${nom} » (matricule ${payload.matricule}) enregistré.`);
        }
        closeModal();
        await onSaved();
      } catch (err) {
        if (err.message.toLowerCase().includes("matricule")) {
          matInput.classList.add("invalid");
          matErr.textContent = err.message;
          matErr.style.display = "block";
        } else {
          genErr.textContent = err.message;
          genErr.style.display = "block";
        }
      }
    },
  });
}

/* =========================================================================
   3. FILIÈRES
   ========================================================================= */
async function renderFilieres() {
  const [filieres, ues] = await Promise.all([api("/api/filieres"), api("/api/ues")]);

  const cards = filieres
    .map(
      (f) => `
      <div class="card">
        <div class="filiere-card-top">
          ${filiereBadge(f.code)}
          <div>
            <button class="icon-btn sage" title="Modifier" data-edit="${f.id_filiere}">✎</button>
            <button class="icon-btn danger" title="Supprimer" data-del="${f.id_filiere}">🗑</button>
          </div>
        </div>
        <h3 class="filiere-title">${esc(f.libelle)}</h3>
        <p class="filiere-desc">${esc(f.description || "Aucune description renseignée.")}</p>
        <div class="filiere-metrics">
          <div>
            <div class="filiere-metric-label">Effectif inscrit</div>
            <div class="filiere-metric-val">${f.nb_etudiants} étudiant(s)</div>
          </div>
          <div>
            <div class="filiere-metric-label">Moyenne filière</div>
            <div class="filiere-metric-val">${f.moyenne_filiere !== null ? `${fmtNote(f.moyenne_filiere)} / 20` : "—"}</div>
          </div>
          <div>
            <div class="filiere-metric-label">UE communes</div>
            <div class="filiere-metric-val">${ues.length} UE</div>
          </div>
        </div>
      </div>`
    )
    .join("");

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Filières</h1>
        <p class="page-subtitle">Parcours d'enseignement Bachelor 3 partageant les quatre unités d'enseignement</p>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btn-add-fil">+ Nouvelle filière</button>
      </div>
    </div>
    <div class="filieres-grid">${cards}</div>
  `;

  function openFiliereModal(fil = null) {
    const isEdit = Boolean(fil);
    const wrap = document.createElement("div");
    wrap.style.display = "flex";
    wrap.style.flexDirection = "column";
    wrap.style.gap = "14px";
    wrap.innerHTML = `
      <div class="field"><label>Code *</label><input id="f-code" class="input" value="${isEdit ? esc(fil.code) : ""}" /></div>
      <div class="field"><label>Libellé *</label><input id="f-lib" class="input" value="${isEdit ? esc(fil.libelle) : ""}" /></div>
      <div class="field"><label>Description</label><input id="f-desc" class="input" value="${isEdit ? esc(fil.description) : ""}" /></div>
      <div class="field-error" id="f-err" style="display:none"></div>
    `;
    openModal({
      title: isEdit ? "Modifier la filière" : "Nouvelle filière",
      bodyEl: wrap,
      onConfirm: async () => {
        const body = {
          code: wrap.querySelector("#f-code").value,
          libelle: wrap.querySelector("#f-lib").value,
          description: wrap.querySelector("#f-desc").value,
        };
        try {
          if (isEdit) await api(`/api/filieres/${fil.id_filiere}`, { method: "PUT", body });
          else await api("/api/filieres", { method: "POST", body });
          toast(isEdit ? "Filière mise à jour." : "Filière ajoutée.");
          closeModal();
          renderFilieres();
        } catch (err) {
          const e = wrap.querySelector("#f-err");
          e.textContent = err.message;
          e.style.display = "block";
        }
      },
    });
  }

  document.getElementById("btn-add-fil").onclick = () => openFiliereModal();
  content.querySelectorAll("[data-edit]").forEach((btn) => {
    const fil = filieres.find((x) => x.id_filiere === Number(btn.dataset.edit));
    btn.onclick = () => openFiliereModal(fil);
  });
  content.querySelectorAll("[data-del]").forEach((btn) => {
    const fil = filieres.find((x) => x.id_filiere === Number(btn.dataset.del));
    btn.onclick = () =>
      confirmAction({
        title: "Supprimer la filière ?",
        message: `Souhaitez-vous supprimer la filière « ${fil.code} — ${fil.libelle} » ?`,
        onConfirm: async () => {
          await api(`/api/filieres/${fil.id_filiere}`, { method: "DELETE" });
          toast(`Filière « ${fil.code} » supprimée.`);
          renderFilieres();
        },
      });
  });
}

/* =========================================================================
   4. UNITÉS D'ENSEIGNEMENT
   ========================================================================= */
async function renderUEs() {
  const ues = await api("/api/ues");
  const totalCoeff = ues.reduce((sum, u) => sum + Number(u.coefficient), 0);

  const rows = ues
    .map(
      (u) => `
      <tr>
        <td><span class="badge sage">${esc(u.code)}</span></td>
        <td>
          <div><strong>${esc(u.intitule)}</strong></div>
          <div class="muted">${esc(u.description || "—")}</div>
        </td>
        <td><span class="badge beige">Coeff. ${u.coefficient}</span></td>
        <td class="num"><strong>${u.stats.moyenne_classe !== null ? `${fmtNote(u.stats.moyenne_classe)} / 20` : "—"}</strong></td>
        <td class="num">${u.stats.taux_reussite.toFixed(0)} %</td>
        <td class="actions-cell">
          <button class="icon-btn sage" title="Modifier" data-edit="${u.id_ue}">✎</button>
          <button class="icon-btn danger" title="Supprimer" data-del="${u.id_ue}">🗑</button>
        </td>
      </tr>`
    )
    .join("");

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Unités d'enseignement</h1>
        <p class="page-subtitle">UE communes aux filières IABD et GL — Coefficients modifiables dynamiquement</p>
      </div>
      <div class="header-actions">
        <button class="btn btn-primary" id="btn-add-ue">+ Ajouter une UE</button>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h3 class="card-title" style="margin:0">Programme commun Bachelor 3</h3>
        <span class="badge beige">Total coefficients : ${totalCoeff}</span>
      </div>
      <div class="table-wrap">
        <table class="clean">
          <thead>
            <tr><th>Code</th><th>Intitulé et description</th><th>Coefficient</th><th class="num">Moyenne classe</th><th class="num">Réussite</th><th>Actions</th></tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </div>
  `;

  function openUEModal(ue = null) {
    const isEdit = Boolean(ue);
    const wrap = document.createElement("div");
    wrap.style.display = "flex";
    wrap.style.flexDirection = "column";
    wrap.style.gap = "14px";
    wrap.innerHTML = `
      <div class="field"><label>Code *</label><input id="u-code" class="input" value="${isEdit ? esc(ue.code) : ""}" /></div>
      <div class="field"><label>Intitulé *</label><input id="u-int" class="input" value="${isEdit ? esc(ue.intitule) : ""}" /></div>
      <div class="field">
        <label>Coefficient *</label>
        <input id="u-coeff" class="input" type="text" value="${isEdit ? ue.coefficient : ""}" />
        <div class="field-help">La modification recalcule instantanément les moyennes générales.</div>
      </div>
      <div class="field"><label>Description</label><input id="u-desc" class="input" value="${isEdit ? esc(ue.description) : ""}" /></div>
      <div class="field-error" id="u-err" style="display:none"></div>
    `;
    openModal({
      title: isEdit ? "Modifier l'UE" : "Nouvelle unité d'enseignement",
      bodyEl: wrap,
      onConfirm: async () => {
        const body = {
          code: wrap.querySelector("#u-code").value,
          intitule: wrap.querySelector("#u-int").value,
          coefficient: wrap.querySelector("#u-coeff").value,
          description: wrap.querySelector("#u-desc").value,
        };
        try {
          if (isEdit) await api(`/api/ues/${ue.id_ue}`, { method: "PUT", body });
          else await api("/api/ues", { method: "POST", body });
          toast(isEdit ? "UE mise à jour et moyennes recalculées." : "UE ajoutée.");
          closeModal();
          renderUEs();
        } catch (err) {
          const e = wrap.querySelector("#u-err");
          e.textContent = err.message;
          e.style.display = "block";
        }
      },
    });
  }

  document.getElementById("btn-add-ue").onclick = () => openUEModal();
  content.querySelectorAll("[data-edit]").forEach((btn) => {
    const ue = ues.find((x) => x.id_ue === Number(btn.dataset.edit));
    btn.onclick = () => openUEModal(ue);
  });
  content.querySelectorAll("[data-del]").forEach((btn) => {
    const ue = ues.find((x) => x.id_ue === Number(btn.dataset.del));
    btn.onclick = () =>
      confirmAction({
        title: "Supprimer l'UE ?",
        message: `Confirmez-vous la suppression de « ${ue.intitule} » ?`,
        onConfirm: async () => {
          await api(`/api/ues/${ue.id_ue}`, { method: "DELETE" });
          toast(`UE « ${ue.intitule} » supprimée.`);
          renderUEs();
        },
      });
  });
}

/* =========================================================================
   5. NOTES & RÉSULTATS
   ========================================================================= */
async function renderNotes() {
  const [etudiants, ues, filieres] = await Promise.all([
    api("/api/etudiants"),
    api("/api/ues"),
    api("/api/filieres"),
  ]);

  if (etudiants.length && !etudiants.some((e) => e.id_etudiant === state.notesStudentId)) {
    state.notesStudentId = etudiants[0].id_etudiant;
  }
  if (ues.length && !ues.some((u) => u.id_ue === state.notesUeId)) {
    state.notesUeId = ues[0].id_ue;
  }

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Notes &amp; Résultats</h1>
        <p class="page-subtitle">Évaluations sur 20 (50 % Contrôle continu + 50 % Examen final) — Moyennes automatiques</p>
      </div>
    </div>

    <div class="tabs">
      <button class="tab-btn ${state.notesTab === "etudiant" ? "active" : ""}" data-tab="etudiant">Par étudiant &amp; Bulletin</button>
      <button class="tab-btn ${state.notesTab === "ue" ? "active" : ""}" data-tab="ue">Par UE</button>
      <button class="tab-btn ${state.notesTab === "classement" ? "active" : ""}" data-tab="classement">Classement général</button>
    </div>

    <div id="notes-tab-body"></div>
  `;

  content.querySelectorAll(".tab-btn").forEach((b) => {
    b.onclick = () => {
      state.notesTab = b.dataset.tab;
      renderNotes();
    };
  });

  const body = document.getElementById("notes-tab-body");

  function openNoteModal(id_etudiant, id_ue, title, cc, exam) {
    const wrap = document.createElement("div");
    wrap.style.display = "flex";
    wrap.style.flexDirection = "column";
    wrap.style.gap = "14px";
    wrap.innerHTML = `
      <div class="muted">Barème sur 20 • Moyenne = 50 % CC + 50 % Examen • Validation ≥ 10/20</div>
      <div class="field"><label>Contrôle continu /20 (50 %)</label><input id="n-cc" class="input" type="text" placeholder="Ex. 14.5" value="${cc !== null && cc !== undefined ? cc : ""}" /></div>
      <div class="field"><label>Examen final /20 (50 %)</label><input id="n-exam" class="input" type="text" placeholder="Ex. 16" value="${exam !== null && exam !== undefined ? exam : ""}" /></div>
      <div class="field-error" id="n-err" style="display:none"></div>
    `;
    openModal({
      title,
      bodyEl: wrap,
      onConfirm: async () => {
        try {
          await api("/api/notes", {
            method: "POST",
            body: {
              id_etudiant,
              id_ue,
              note_cc: wrap.querySelector("#n-cc").value,
              note_examen: wrap.querySelector("#n-exam").value,
            },
          });
          toast("Notes enregistrées et moyennes recalculées.");
          closeModal();
          renderNotes();
        } catch (err) {
          const e = wrap.querySelector("#n-err");
          e.textContent = err.message;
          e.style.display = "block";
        }
      },
    });
  }

  if (state.notesTab === "etudiant") {
    if (!etudiants.length) {
      body.innerHTML = '<div class="card"><div class="empty-state">Aucun étudiant enregistré.</div></div>';
      return;
    }
    const b = await api(`/api/bulletin/${state.notesStudentId}`);
    const rows = b.ues
      .map(
        (u) => `
        <tr>
          <td><span class="badge sage">${esc(u.code_ue)}</span></td>
          <td><strong>${esc(u.intitule_ue)}</strong></td>
          <td class="num">${u.coefficient}</td>
          <td class="num">${fmtNote(u.note_cc)}</td>
          <td class="num">${fmtNote(u.note_examen)}</td>
          <td class="num"><strong>${fmtNote(u.moyenne)}</strong></td>
          <td>${statusBadge(u.statut)}</td>
          <td class="actions-cell">
            <button class="icon-btn sage" title="Saisir / Modifier" data-ue-edit="${u.id_ue}">✎</button>
            <button class="icon-btn danger" title="Supprimer" data-ue-del="${u.id_ue}">🗑</button>
          </td>
        </tr>`
      )
      .join("");

    body.innerHTML = `
      <div class="card">
        <div class="toolbar">
          <div class="field grow" style="max-width:420px">
            <label>Étudiant sélectionné</label>
            <select id="n-stu-select" class="select">
              ${etudiants.map((e) => `<option value="${e.id_etudiant}" ${e.id_etudiant === state.notesStudentId ? "selected" : ""}>#${e.matricule} — ${esc(e.nom)} (${esc(e.code_filiere)})</option>`).join("")}
            </select>
          </div>
          <div style="margin-left:auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
            <span class="badge sage" style="padding:7px 14px;font-size:13px">Moyenne : ${fmtNote(b.moyenne_generale)} / 20</span>
            ${statusBadge(b.decision)}
            <a class="btn btn-secondary btn-sm" href="/api/export/bulletin/${b.id_etudiant}">Relevé .txt</a>
          </div>
        </div>
        <div class="table-wrap">
          <table class="clean">
            <thead><tr><th>Code</th><th>Unité d'enseignement</th><th class="num">Coeff.</th><th class="num">CC /20</th><th class="num">Examen /20</th><th class="num">Moyenne UE</th><th>Statut</th><th>Actions</th></tr></thead>
            <tbody>${rows}</tbody>
          </table>
        </div>
        <div style="display:flex;justify-content:space-between;margin-top:16px" class="muted">
          <span>Filière : ${esc(b.code_filiere)} (${esc(b.libelle_filiere)}) • UE évaluées : ${b.nb_ue_completes}/${b.nb_ue_total}</span>
          <span><strong>Mention : ${esc(b.mention)}</strong></span>
        </div>
      </div>
    `;

    document.getElementById("n-stu-select").onchange = (e) => {
      state.notesStudentId = Number(e.target.value);
      renderNotes();
    };
    body.querySelectorAll("[data-ue-edit]").forEach((btn) => {
      const u = b.ues.find((x) => x.id_ue === Number(btn.dataset.ueEdit));
      btn.onclick = () => openNoteModal(b.id_etudiant, u.id_ue, `${b.nom} — ${u.intitule_ue}`, u.note_cc, u.note_examen);
    });
    body.querySelectorAll("[data-ue-del]").forEach((btn) => {
      const u = b.ues.find((x) => x.id_ue === Number(btn.dataset.ueDel));
      btn.onclick = () =>
        confirmAction({
          title: "Supprimer les notes ?",
          message: `Effacer les notes de ${b.nom} pour ${u.intitule_ue} ?`,
          onConfirm: async () => {
            await api(`/api/notes?id_etudiant=${b.id_etudiant}&id_ue=${u.id_ue}`, { method: "DELETE" });
            toast("Notes supprimées.");
            renderNotes();
          },
        });
    });
  } else if (state.notesTab === "ue") {
    const filParam = state.notesFilterFiliere !== "ALL" ? `?id_filiere=${state.notesFilterFiliere}` : "";
    const data = await api(`/api/notes/ue/${state.notesUeId}${filParam}`);
    const ueObj = ues.find((u) => u.id_ue === state.notesUeId);
    const st = data.stats;

    const rows = data.rows
      .map(
        (r) => `
        <tr>
          <td>${r.matricule}</td>
          <td><strong>${esc(r.nom)}</strong></td>
          <td>${filiereBadge(r.code_filiere)}</td>
          <td class="num">${fmtNote(r.note_cc)}</td>
          <td class="num">${fmtNote(r.note_examen)}</td>
          <td class="num"><strong>${fmtNote(r.moyenne)}</strong></td>
          <td>${statusBadge(r.statut)}</td>
          <td class="actions-cell">
            <button class="icon-btn sage" title="Saisir / Modifier" data-etu-edit="${r.id_etudiant}">✎</button>
          </td>
        </tr>`
      )
      .join("");

    body.innerHTML = `
      <div class="card">
        <div class="toolbar">
          <div class="field" style="width:300px">
            <label>Unité d'enseignement</label>
            <select id="n-ue-select" class="select">
              ${ues.map((u) => `<option value="${u.id_ue}" ${u.id_ue === state.notesUeId ? "selected" : ""}>${esc(u.code)} — ${esc(u.intitule)} (c.${u.coefficient})</option>`).join("")}
            </select>
          </div>
          <div class="field" style="width:160px">
            <label>Filière</label>
            <select id="n-ue-fil" class="select">
              <option value="ALL">Toutes</option>
              ${filieres.map((f) => `<option value="${f.id_filiere}" ${String(f.id_filiere) === String(state.notesFilterFiliere) ? "selected" : ""}>${esc(f.code)}</option>`).join("")}
            </select>
          </div>
          <span class="badge beige" style="margin-left:auto;margin-bottom:6px">
            Moy. ${fmtNote(st.moyenne_classe)} • Min ${fmtNote(st.note_min)} • Max ${fmtNote(st.note_max)} • Réussite ${st.taux_reussite.toFixed(0)}%
          </span>
        </div>
        <div class="table-wrap">
          <table class="clean">
            <thead><tr><th>Matricule</th><th>Étudiant</th><th>Filière</th><th class="num">CC /20</th><th class="num">Examen /20</th><th class="num">Moyenne UE</th><th>Statut</th><th>Éditer</th></tr></thead>
            <tbody>${rows || '<tr><td colspan="8" class="empty-state">Aucun étudiant trouvé.</td></tr>'}</tbody>
          </table>
        </div>
      </div>
    `;

    document.getElementById("n-ue-select").onchange = (e) => {
      state.notesUeId = Number(e.target.value);
      renderNotes();
    };
    document.getElementById("n-ue-fil").onchange = (e) => {
      state.notesFilterFiliere = e.target.value;
      renderNotes();
    };
    body.querySelectorAll("[data-etu-edit]").forEach((btn) => {
      const r = data.rows.find((x) => x.id_etudiant === Number(btn.dataset.etuEdit));
      btn.onclick = () => openNoteModal(r.id_etudiant, state.notesUeId, `${r.nom} — ${ueObj.intitule}`, r.note_cc, r.note_examen);
    });
  } else {
    const filParam = state.notesFilterFiliere !== "ALL" ? `?id_filiere=${state.notesFilterFiliere}` : "";
    const list = await api(`/api/classement${filParam}`);
    const rows = list
      .map(
        (b) => `
        <tr>
          <td><strong>${b.rang !== null ? `#${b.rang}` : "—"}</strong></td>
          <td>${b.matricule}</td>
          <td><strong>${esc(b.nom)}</strong></td>
          <td>${filiereBadge(b.code_filiere)}</td>
          <td>${b.nb_ue_completes}/${b.nb_ue_total}</td>
          <td class="num"><strong>${b.moyenne_generale !== null ? `${fmtNote(b.moyenne_generale)} / 20` : "—"}</strong></td>
          <td>${esc(b.mention)}</td>
          <td>${statusBadge(b.decision)}</td>
          <td><button class="icon-btn sage" title="Bulletin" data-open-bul="${b.id_etudiant}">📄</button></td>
        </tr>`
      )
      .join("");

    body.innerHTML = `
      <div class="card">
        <div class="toolbar">
          <div class="field" style="width:200px">
            <label>Filtrer par filière</label>
            <select id="cl-fil" class="select">
              <option value="ALL">Toutes les filières</option>
              ${filieres.map((f) => `<option value="${f.id_filiere}" ${String(f.id_filiere) === String(state.notesFilterFiliere) ? "selected" : ""}>${esc(f.code)}</option>`).join("")}
            </select>
          </div>
          <a class="btn btn-primary" style="margin-left:auto" href="/api/export/classement.csv${filParam}">Exporter CSV (Excel)</a>
        </div>
        <div class="table-wrap">
          <table class="clean">
            <thead><tr><th>Rang</th><th>Matricule</th><th>Étudiant</th><th>Filière</th><th>UE éval.</th><th class="num">Moyenne</th><th>Mention</th><th>Décision</th><th>Bulletin</th></tr></thead>
            <tbody>${rows || '<tr><td colspan="9" class="empty-state">Aucun résultat disponible.</td></tr>'}</tbody>
          </table>
        </div>
      </div>
    `;

    document.getElementById("cl-fil").onchange = (e) => {
      state.notesFilterFiliere = e.target.value;
      renderNotes();
    };
    body.querySelectorAll("[data-open-bul]").forEach((btn) => {
      btn.onclick = () => {
        state.notesStudentId = Number(btn.dataset.openBul);
        state.notesTab = "etudiant";
        renderNotes();
      };
    });
  }
}

/* =========================================================================
   6. PARAMÈTRES & SAUVEGARDES
   ========================================================================= */
async function renderParametres() {
  const [meta, backups] = await Promise.all([api("/api/meta"), api("/api/backups")]);
  const rows = backups
    .map(
      (b) => `
      <tr>
        <td><strong>${esc(b.name)}</strong></td>
        <td>${esc(b.date)}</td>
        <td><span class="badge beige">${b.size_kb} Ko</span></td>
        <td class="actions-cell">
          <a class="btn btn-secondary btn-sm" href="/api/backups/download/${encodeURIComponent(b.name)}">Télécharger</a>
          <button class="btn btn-danger-soft btn-sm" data-restore="${esc(b.name)}">Restaurer</button>
        </td>
      </tr>`
    )
    .join("");

  content.innerHTML = `
    <div class="page-header">
      <div>
        <h1 class="page-title">Paramètres</h1>
        <p class="page-subtitle">Sauvegarde sécurisée de la base SQLite et récapitulatif des règles de gestion</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h3 class="card-title" style="margin:0">Sauvegarde et restauration des données</h3>
          <div class="muted" style="margin-top:4px">Base active : ${esc(meta.db_path)}</div>
        </div>
        <button class="btn btn-primary" id="btn-backup">+ Sauvegarde rapide</button>
      </div>
      <div class="table-wrap">
        <table class="clean">
          <thead><tr><th>Fichier</th><th>Date</th><th>Taille</th><th>Actions</th></tr></thead>
          <tbody>${rows || '<tr><td colspan="4" class="empty-state">Aucune sauvegarde locale créée pour le moment.</td></tr>'}</tbody>
        </table>
      </div>
    </div>

    <div class="card spacer-top">
      <h3 class="card-title">Règles de gestion actives</h3>
      <div class="rule-row"><span>Plage des matricules</span><span class="badge sage">${meta.matricule_min} à ${meta.matricule_max} (entier unique)</span></div>
      <div class="rule-row"><span>Barème des notes</span><span class="badge sage">${meta.note_min} à ${meta.note_max}</span></div>
      <div class="rule-row"><span>Pondération par UE</span><span class="badge sage">${Math.round(meta.poids_cc * 100)} % CC / ${Math.round(meta.poids_examen * 100)} % Examen</span></div>
      <div class="rule-row"><span>Seuil de validation</span><span class="badge sage">≥ ${meta.seuil_validation} / 20</span></div>
      <div class="rule-row"><span>Application</span><span class="badge beige">${esc(meta.app_name)} v${esc(meta.app_version)} (HTML/CSS + Python/SQLite)</span></div>
    </div>
  `;

  document.getElementById("btn-backup").onclick = async () => {
    try {
      const res = await api("/api/backups", { method: "POST" });
      toast(`Sauvegarde créée : ${res.name}`);
      renderParametres();
    } catch (err) {
      toast(err.message, "err");
    }
  };

  content.querySelectorAll("[data-restore]").forEach((btn) => {
    const name = btn.dataset.restore;
    btn.onclick = () =>
      confirmAction({
        title: "Confirmer la restauration ?",
        message: `La base active sera remplacée par :\n${name}\n\nUne copie de sécurité (.before_restore) sera créée automatiquement.`,
        confirmLabel: "Restaurer",
        onConfirm: async () => {
          await api("/api/backups/restore", { method: "POST", body: { name } });
          toast("Base de données restaurée avec succès.");
          renderParametres();
        },
      });
  });
}

/* ---------- Démarrage ---------- */
(async () => {
  try {
    state.meta = await api("/api/meta");
    document.getElementById("footer-version").textContent = `Version ${state.meta.app_version} • SQLite local`;
  } catch (_) {}
  const params = new URLSearchParams(window.location.search);
  const startPage = params.get("page");
  const startTab = params.get("tab");
  if (startTab && ["etudiant", "ue", "classement"].includes(startTab)) {
    state.notesTab = startTab;
  }
  if (startPage && ["dashboard", "etudiants", "filieres", "ues", "notes", "parametres"].includes(startPage)) {
    navigate(startPage);
  } else {
    renderCurrentPage();
  }
})();
