// ── app.js ────────────────────────────────────────────────────────────────────
// All frontend JavaScript for CropGuard AI
// This file is linked in index.html via <script src="app.js"></script>
// Make sure to REMOVE the <script> block inside index.html when using this file

// ── CONFIG ────────────────────────────────────────────────────────────────────
const API_BASE = "http://localhost:5000";
// Change to your deployed URL when hosting:
// const API_BASE = "https://your-backend.onrender.com";


// ── DOM ELEMENT REFERENCES ────────────────────────────────────────────────────
// Grab all elements we'll manipulate — done once at top, not inside functions
const uploadZone  = document.getElementById("upload-zone");
const fileInput   = document.getElementById("file-input");
const previewWrap = document.getElementById("preview-wrap");
const previewImg  = document.getElementById("preview-img");
const analyzeBtn  = document.getElementById("analyze-btn");
const resultArea  = document.getElementById("result-area");
const errorToast  = document.getElementById("error-toast");


// ── DRAG & DROP ───────────────────────────────────────────────────────────────

// Fires continuously while user drags file over the zone
uploadZone.addEventListener("dragover", (e) => {
  e.preventDefault();                        // Prevent browser from opening the file
  uploadZone.classList.add("drag-active");   // Green highlight
});

// Fires when drag leaves the zone boundaries
uploadZone.addEventListener("dragleave", () => {
  uploadZone.classList.remove("drag-active");
});

// Fires when user releases/drops the file onto the zone
uploadZone.addEventListener("drop", (e) => {
  e.preventDefault();
  uploadZone.classList.remove("drag-active");
  const file = e.dataTransfer.files[0];   // Get first dropped file only
  if (file) handleFile(file);
});

// Fires when user picks a file via the hidden <input type="file">
fileInput.addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (file) handleFile(file);
});


// ── HANDLE FILE SELECTION ─────────────────────────────────────────────────────
function handleFile(file) {

  // Client-side validation (backend validates too — defense in depth)
  const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
  if (!allowedTypes.includes(file.type)) {
    showError("Please upload a JPG, PNG, or WEBP image.");
    return;
  }

  const maxBytes = 10 * 1024 * 1024;   // 10MB
  if (file.size > maxBytes) {
    showError("File too large. Maximum size is 10MB.");
    return;
  }

  // Read file as base64 data URL so we can display it as <img> preview
  const reader = new FileReader();

  reader.onload = (e) => {
    previewImg.src = e.target.result;    // Set preview image src to data URL
    uploadZone.style.display = "none";   // Hide upload zone
    previewWrap.style.display = "block"; // Show preview image
    analyzeBtn.disabled = false;         // Enable analyze button
  };

  reader.readAsDataURL(file);   // Triggers reader.onload when done
}


// ── RESET UPLOAD ──────────────────────────────────────────────────────────────
function resetUpload() {
  // Clear image preview
  previewImg.src = "";
  previewWrap.style.display = "none";
  uploadZone.style.display  = "block";

  // Reset file input — allows re-uploading the same file
  fileInput.value = "";

  // Reset button
  analyzeBtn.disabled    = true;
  analyzeBtn.textContent = "Analyze Leaf →";

  // Reset result area to empty state
  resultArea.innerHTML = getEmptyStateHTML();
}


// ── ANALYZE IMAGE — POST TO BACKEND ──────────────────────────────────────────
async function analyzeImage() {

  const file = fileInput.files[0];
  if (!file) {
    showError("Please select an image first.");
    return;
  }

  // UI: enter loading state
  analyzeBtn.disabled    = true;
  analyzeBtn.textContent = "Analyzing...";
  resultArea.innerHTML   = getLoadingHTML();

  try {
    // Build FormData — multipart/form-data format for file upload
    const formData = new FormData();
    formData.append("image", file);
    // "image" key must match request.files["image"] in app.py

    // POST to Flask backend
    const response = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      body: formData
      // Do NOT set Content-Type header manually
      // Browser sets it automatically with correct multipart boundary
    });

    const data = await response.json();

    // Check for backend-level errors
    if (!response.ok || !data.success) {
      throw new Error(data.error || "Prediction failed. Please try again.");
    }

    // Render the result
    showResult(data.prediction);

  } catch (err) {
    // Could be network error (backend not running) or backend error
    const message = err.message.includes("fetch")
      ? "Cannot connect to backend. Make sure Flask is running on port 5000."
      : err.message;

    showError(message);
    resultArea.innerHTML = getEmptyStateHTML("Something went wrong. Please try again.");

  } finally {
    // Always re-enable button — whether success or error
    analyzeBtn.disabled    = false;
    analyzeBtn.textContent = "Analyze Again →";
  }
}


// ── RENDER RESULT ─────────────────────────────────────────────────────────────
function showResult(p) {
  // p = prediction object from backend:
  // { class_name, disease, confidence, severity, cause, symptoms,
  //   solutions, prevention, alternatives }

  // Map severity string → CSS class and label
  const severityMap = {
    none:    { cls: "sev-none",    label: "No disease detected" },
    low:     { cls: "sev-low",     label: "Low severity" },
    medium:  { cls: "sev-medium",  label: "Moderate severity" },
    high:    { cls: "sev-high",    label: "High severity" },
    unknown: { cls: "sev-unknown", label: "Unknown" }
  };

  const sev = severityMap[p.severity] || severityMap.unknown;

  // Build solutions <li> items
  const solutionsHTML = p.solutions
    .map(s => `<li>${s}</li>`)
    .join("");

  // Build top-3 alternative bars
  const alternativesHTML = p.alternatives
    .map(alt => `
      <div class="alt-row">
        <div class="alt-name">${alt.disease.replace(/_/g, " ")}</div>
        <div class="alt-track">
          <div class="alt-fill" data-pct="${alt.confidence}" style="width:0%"></div>
        </div>
        <div class="alt-pct">${alt.confidence.toFixed(1)}%</div>
      </div>
    `).join("");

  // Inject complete result HTML
  resultArea.innerHTML = `
    <div class="result-block">

      <div class="result-plant">
        ${p.class_name.split("_")[0]}
      </div>

      <div class="result-disease">${p.disease}</div>

      <span class="severity-pill ${sev.cls}">${sev.label}</span>

      <div class="confidence-section">
        <div class="confidence-label">
          <span>Model Confidence</span>
          <span>${p.confidence.toFixed(1)}%</span>
        </div>
        <div class="conf-track">
          <div class="conf-fill" id="conf-fill" style="width:0%"></div>
        </div>
      </div>

      <hr class="divider">

      <div class="info-row">
        <div class="info-label">Cause</div>
        <div class="info-value">${p.cause}</div>
      </div>

      <div class="info-row">
        <div class="info-label">Symptoms</div>
        <div class="info-value">${p.symptoms}</div>
      </div>

      <hr class="divider">

      <div class="info-label">Recommended Treatment</div>
      <ul class="solutions-list">${solutionsHTML}</ul>

      <div class="info-row" style="margin-top:12px;">
        <div class="info-label">Prevention</div>
        <div class="info-value">${p.prevention}</div>
      </div>

      <hr class="divider">

      <div class="info-label" style="margin-bottom:10px;">Top Predictions</div>
      ${alternativesHTML}

    </div>
  `;

  // Animate bars AFTER HTML is rendered
  // setTimeout 0 defers until browser completes DOM paint
  setTimeout(() => {
    // Animate main confidence bar
    const fill = document.getElementById("conf-fill");
    if (fill) fill.style.width = p.confidence + "%";

    // Animate each alternative bar using data-pct attribute
    document.querySelectorAll(".alt-fill").forEach(el => {
      el.style.width = el.dataset.pct + "%";
    });
  }, 60);
}


// ── ERROR TOAST ───────────────────────────────────────────────────────────────
function showError(message) {
  errorToast.textContent   = message;
  errorToast.style.display = "block";

  // Auto-dismiss after 4 seconds
  setTimeout(() => {
    errorToast.style.display = "none";
  }, 4000);
}


// ── HTML TEMPLATE HELPERS ─────────────────────────────────────────────────────

function getEmptyStateHTML(message = "Upload a leaf image on the left to begin detection.") {
  return `
    <div class="result-empty">
      <div class="result-empty-icon">🌿</div>
      <p>${message}</p>
    </div>
  `;
}

function getLoadingHTML() {
  return `
    <div class="loading-wrap">
      <div class="spinner"></div>
      <p>Running inference on your image...</p>
    </div>
  `;
}