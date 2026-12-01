/* Polls live detection state and updates the result card */
const Detection = {
  lastSeq: null, lastSpokenTotal: null, lastTotal: null,
  async poll() {
    try {
      const s = await api("/api/detection");
      this.render(s);
    } catch (e) { /* server busy - try again */ }
    setTimeout(() => this.poll(), 250);
  },
  render(s) {
    const cam = s.camera;
    // sync UI with server (page reload / disconnect)
    if (cam === "running" && !Cam.running) Cam.attach();
    if (cam !== "running" && Cam.running) Cam.detach();
    if (cam === "error" && s.error) Cam.showError(s.error);
    const badge = $("camStatus");
    badge.textContent = cam === "running" ? "Connected" : cam === "error" ? "Error" : "Stopped";
    badge.className = "badge-status " + (cam === "running" ? "on" : cam === "error" ? "err" : "");
    $("sysDot").className = "dot " + (cam === "running" ? "on" : cam === "error" ? "err" : "");
    $("sysText").textContent = cam === "running" ? "Camera running" : cam === "error" ? "Camera error" : "Camera stopped";

    $("resCount").textContent = s.total;
    $("resName").textContent = s.gesture;
    $("resLeft").textContent = s.left; $("resRight").textContent = s.right; $("resHands").textContent = s.hands;
    $("resStatus").textContent = cam === "running" ? s.status_text : "Camera stopped";
    $("resConf").textContent = s.confidence ? Math.round(s.confidence * 100) + "%" : "-";
    $("noHand").classList.toggle("d-none", !(cam === "running" && s.hands === 0));
    if (s.total !== this.lastTotal) {
      const el = $("resCount"); el.classList.add("pop"); setTimeout(() => el.classList.remove("pop"), 150);
      this.lastTotal = s.total;
    }

    if (s.hands === 0) this.lastSpokenTotal = null;      // hand left: next gesture is announced again
    if (this.lastSeq === null) this.lastSeq = s.event_seq;
    if (s.event_seq !== this.lastSeq) {
      this.lastSeq = s.event_seq;
      if (s.hands > 0 && s.total !== this.lastSpokenTotal) {   // speak only when stable count changed
        this.lastSpokenTotal = s.total;
        Voice.announce(s.gesture);
      }
      Dashboard.refreshHistory();
    }
  },
};
