/* Camera controls + shared API helper */
async function api(url, opts = {}) {
  const r = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || `Request failed (${r.status})`);
  return data;
}
const $ = (id) => document.getElementById(id);

const Cam = {
  running: false,
  async loadCameras() {
    try {
      const d = await api("/api/cameras");
      $("cameraSelect").innerHTML = d.cameras.length
        ? d.cameras.map((c) => `<option value="${c.index}">${c.name}</option>`).join("")
        : '<option value="0">No camera found</option>';
    } catch (e) { /* keep default option */ }
  },
  showError(msg) { $("camError").textContent = msg; $("camError").classList.toggle("d-none", !msg); },
  attach() {
    this.running = true;
    $("videoFeed").src = "/video_feed?t=" + Date.now();
    $("videoFeed").classList.remove("d-none");
    $("placeholder").classList.add("d-none"); $("loader").classList.add("d-none");
    $("btnStart").disabled = true; $("btnStop").disabled = false;
  },
  detach() {
    this.running = false;
    $("videoFeed").removeAttribute("src");
    $("videoFeed").classList.add("d-none"); $("loader").classList.add("d-none");
    $("placeholder").classList.remove("d-none"); $("noHand").classList.add("d-none");
    $("btnStart").disabled = false; $("btnStop").disabled = true;
  },
  async start() {
    if (this.running) return;
    this.showError(""); Voice.unlock();
    $("btnStart").disabled = true; $("placeholder").classList.add("d-none"); $("loader").classList.remove("d-none");
    try {
      await api("/api/camera/start", { method: "POST", body: JSON.stringify({ index: parseInt($("cameraSelect").value || "0", 10) }) });
      this.attach();
    } catch (e) { this.detach(); this.showError(e.message); }
  },
  async stop() {
    try { await api("/api/camera/stop", { method: "POST" }); } catch (e) { this.showError(e.message); }
    this.detach();
  },
};
