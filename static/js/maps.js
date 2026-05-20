// ═══════════════════════════════════════
// VIEPLUSE — JS CARTES LEAFLET
// ═══════════════════════════════════════

// Icône hôpital personnalisée
function iconeHopital(couleur = '#E74C3C') {
  return L.divIcon({
    html: `<div style="
      background:${couleur};
      width:14px;height:14px;
      border-radius:50%;
      border:2px solid white;
      box-shadow:0 2px 6px rgba(0,0,0,0.3)
    "></div>`,
    iconSize: [14, 14],
    className: ''
  });
}

// Icône ambulance
function iconeAmbulance() {
  return L.divIcon({
    html: `<div style="
      background:#E67E22;
      width:16px;height:16px;
      border-radius:4px;
      border:2px solid white;
      box-shadow:0 2px 6px rgba(0,0,0,0.3);
      display:flex;align-items:center;justify-content:center;
      color:white;font-size:9px;
    "><i class='fa fa-truck-medical'></i></div>`,
    iconSize: [16, 16],
    className: ''
  });
}

// Initialiser une carte de base
function initCarte(elementId, lat = 9.5370, lng = -13.6773, zoom = 8) {
  const carte = L.map(elementId, {
    zoomControl: true,
    scrollWheelZoom: true
  }).setView([lat, lng], zoom);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 18
  }).addTo(carte);

  return carte;
}