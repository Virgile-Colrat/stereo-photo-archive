const $ = (id) => document.getElementById(id);
let photos = [];
let map = null;
let markerLayer = null;

const escapeHTML = (value = "") => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[char]));

function keywordsFor(photo) {
  if (Array.isArray(photo.keywords)) return photo.keywords;
  return String(photo.keywords || "").split(";").map((item) => item.trim()).filter(Boolean);
}
function hasCoordinates(photo) {
  return photo.latitude !== null && photo.latitude !== undefined && photo.latitude !== "" &&
    photo.longitude !== null && photo.longitude !== undefined && photo.longitude !== "" &&
    Number.isFinite(Number(photo.latitude)) && Number.isFinite(Number(photo.longitude));
}
function searchableText(photo) {
  return [photo.id, photo.title, photo.date, photo.location, photo.inscription,
    photo.description, ...keywordsFor(photo)].join(" ").toLocaleLowerCase();
}

async function init() {
  try {
    const response = await fetch("data/photos.json");
    if (!response.ok) throw new Error(`Le catalogue n’a pas pu être chargé (HTTP ${response.status}).`);
    photos = await response.json();
    buildFilters();
    renderGallery();
  } catch (error) {
    $("gallery").innerHTML = `<p class="empty-state">${escapeHTML(error.message)}</p>`;
  }
}

function buildFilters() {
  const keywordList = [...new Set(photos.flatMap(keywordsFor))].sort((a, b) => a.localeCompare(b));
  keywordList.forEach((keyword) => $("keyword-filter").add(new Option(keyword, keyword)));

  const years = [...new Set(photos.map((photo) => {
    const match = String(photo.date || "").match(/(?:18|19|20)\d{2}/);
    return match ? match[0] : null;
  }).filter(Boolean))].sort().reverse();
  years.forEach((year) => $("date-filter").add(new Option(year, year)));
}

function filteredPhotos() {
  const query = $("search").value.trim().toLocaleLowerCase();
  const keyword = $("keyword-filter").value;
  const year = $("date-filter").value;
  return photos.filter((photo) =>
    (!query || searchableText(photo).includes(query)) &&
    (!keyword || keywordsFor(photo).includes(keyword)) &&
    (!year || String(photo.date || "").includes(year))
  );
}

function renderGallery() {
  const list = filteredPhotos();
  $("photo-count").textContent = `(${list.length})`;
  $("gallery").innerHTML = list.map((photo) => {
    const image = photo.thumbnail
      ? `<img loading="lazy" src="${escapeHTML(photo.thumbnail)}" alt="${escapeHTML(photo.title || photo.id)}">`
      : '<div class="placeholder" aria-hidden="true">◎</div>';
    return `<article class="photo-card" data-id="${escapeHTML(photo.id)}" tabindex="0" role="button" aria-label="Ouvrir ${escapeHTML(photo.title || photo.id)}">
      <div class="thumb">${image}</div>
      <div class="card-meta">
        <h3>${escapeHTML(photo.title || photo.id)}</h3>
        <p>${escapeHTML([photo.date, photo.location].filter(Boolean).join(" · ") || "Photographie stéréoscopique historique")}</p>
        <div class="chips">${keywordsFor(photo).slice(0, 3).map((tag) => `<span class="chip">${escapeHTML(tag)}</span>`).join("")}</div>
      </div>
    </article>`;
  }).join("");
  $("empty-state").hidden = list.length !== 0;

  document.querySelectorAll(".photo-card").forEach((card) => {
    const open = () => showPhoto(card.dataset.id);
    card.addEventListener("click", open);
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        open();
      }
    });
  });
  updateMapMarkers(list);
}

function showPhoto(id) {
  const photo = photos.find((item) => item.id === id);
  if (!photo) return;
  const preview = photo.thumbnail || photo.image;
  const image = preview
    ? `<img src="${escapeHTML(preview)}" alt="${escapeHTML(photo.title || photo.id)}">`
    : '<div class="placeholder">◎</div>';
  const fields = [
    ["Date", photo.date],
    ["Lieu", photo.location],
    ["Inscription sur la diapositive originale", photo.inscription],
    ["Description", photo.description],
    ["Précision de la localisation", ({ exact: "Exacte", approximate: "Approximative", region: "Régionale", unknown: "Inconnue" })[photo.location_precision] || photo.location_precision]
  ];
  $("dialog-content").innerHTML = `<div class="detail-layout">
    <div class="detail-image">${image}</div>
    <div class="detail-info">
      <p class="eyebrow">PHOTOGRAPHIE D’ARCHIVE · ${escapeHTML(photo.id)}</p>
      <h2>${escapeHTML(photo.title || photo.id)}</h2>
      ${fields.filter(([, value]) => value).map(([label, value]) =>
        `<dl><dt>${escapeHTML(label)}</dt><dd>${escapeHTML(value)}</dd></dl>`).join("")}
      <div class="chips">${keywordsFor(photo).map((tag) => `<span class="chip">${escapeHTML(tag)}</span>`).join("")}</div>
      ${photo.image ? `<button class="download" id="download-original" type="button">Télécharger l’original en pleine résolution ↓</button>` : "<p>Le fichier en pleine résolution n’a pas encore été ajouté.</p>"}
      ${hasCoordinates(photo) ? '<div id="detail-map" class="detail-map" aria-label="Photo location map"></div>' : ""}
    </div>
  </div>`;
  $("photo-dialog").showModal();

  if (photo.image) {
    const downloadButton = $("download-original");
    if (downloadButton) {
      let directOpenFallback = false;
      downloadButton.addEventListener("click", async () => {
        if (directOpenFallback) {
          window.open(photo.image, "_blank", "noopener");
          return;
        }
        downloadButton.disabled = true;
        downloadButton.textContent = "Préparation du téléchargement…";
        try {
          const response = await fetch(photo.image, { mode: "cors" });
          if (!response.ok) throw new Error(`Download request failed (HTTP ${response.status}).`);
          const blob = await response.blob();
          const objectUrl = URL.createObjectURL(blob);
          const anchor = document.createElement("a");
          const fallbackName = photo.id + ".jpg";
          anchor.href = objectUrl;
          anchor.download = photo.download_filename || decodeURIComponent(new URL(photo.image).pathname.split("/").pop()) || fallbackName;
          document.body.appendChild(anchor);
          anchor.click();
          anchor.remove();
          setTimeout(() => URL.revokeObjectURL(objectUrl), 1500);
          downloadButton.textContent = "Téléchargement lancé ✓";
        } catch (error) {
          directOpenFallback = true;
          downloadButton.disabled = false;
          downloadButton.textContent = "Ouvrir l’image originale ↗";
        }
      });
    }
  }

  if (hasCoordinates(photo)) {
    const detailMapElement = $("detail-map");
    if (detailMapElement && window.L) {
      const detailMap = L.map(detailMapElement, { scrollWheelZoom: false, attributionControl: true })
        .setView([Number(photo.latitude), Number(photo.longitude)], photo.location_precision === "exact" ? 13 : 8);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; Contributeurs OpenStreetMap"
      }).addTo(detailMap);
      L.marker([Number(photo.latitude), Number(photo.longitude)]).addTo(detailMap);
    }
  }
}

function updateMapMarkers(list) {
  if (!map || !markerLayer) return;
  markerLayer.clearLayers();
  list.filter(hasCoordinates).forEach((photo) => {
    L.marker([Number(photo.latitude), Number(photo.longitude)])
      .bindPopup(`<strong>${escapeHTML(photo.title || photo.id)}</strong><br>${escapeHTML(photo.date || "")}`)
      .on("click", () => showPhoto(photo.id))
      .addTo(markerLayer);
  });
}

document.querySelectorAll(".tab").forEach((button) => button.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach((tab) => tab.classList.toggle("active", tab === button));
  const mapSelected = button.dataset.view === "map";
  $("gallery-view").hidden = mapSelected;
  $("map-view").hidden = !mapSelected;
  if (mapSelected && !map && window.L) {
    map = L.map("map").setView([46.5, 2.5], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; Contributeurs OpenStreetMap"
    }).addTo(map);
    markerLayer = L.layerGroup().addTo(map);
    updateMapMarkers(filteredPhotos());
  }
  if (mapSelected && map) setTimeout(() => map.invalidateSize(), 100);
}));

["search", "keyword-filter", "date-filter"].forEach((id) =>
  $(id).addEventListener(id === "search" ? "input" : "change", renderGallery)
);
$("clear-filters").addEventListener("click", () => {
  $("search").value = "";
  $("keyword-filter").value = "";
  $("date-filter").value = "";
  renderGallery();
});
$("close-dialog").addEventListener("click", () => $("photo-dialog").close());
$("photo-dialog").addEventListener("click", (event) => {
  if (event.target === $("photo-dialog")) $("photo-dialog").close();
});

init();
