/* Dashboard wiring: stats, history, buttons, startup */
const Dashboard = {
  fmt(sec) { const m = Math.floor(sec / 60), s = sec % 60, h = Math.floor(m / 60);
    const p = (n) => String(n).padStart(2, "0"); return h ? `${p(h)}:${p(m % 60)}:${p(s)}` : `${p(m)}:${p(s)}`; },
  async refreshStats() {
    try {
      const s = await api("/api/statistics");
      $("stTotal").textContent = s.total_detections; $("stCurrent").textContent = s.current_count;
      $("stHands").textContent = s.hands; $("stFps").textContent = s.fps;
      $("stMost").textContent = s.most_common ? `${s.most_common.count} (${s.most_common.times}x)` : "-";
      $("stDuration").textContent = this.fmt(s.duration);
      Charts.update(s);
    } catch (e) {}
  },
  async refreshHistory() {
    try {
      const d = await api("/api/history?limit=50");
      $("historyBody").innerHTML = d.history.length ? d.history.map((r) =>
        `<tr><td>${r.id}</td><td>${r.date}</td><td>${r.time}</td><td>${r.left}</td><td>${r.right}</td><td>${r.total}</td><td>${r.gesture}</td></tr>`).join("")
        : '<tr><td colspan="7" class="text-center muted">No detections yet.</td></tr>';
    } catch (e) {}
  },
  init() {
    Charts.init(); Voice.init(); Cam.loadCameras();
    $("btnStart").onclick = () => Cam.start();
    $("btnStop").onclick = () => Cam.stop();
    $("btnHeroStart").onclick = () => { $("live").scrollIntoView(); Cam.start(); };
    $("btnRefreshCams").onclick = () => Cam.loadCameras();
    $("btnRefresh").onclick = () => this.refreshHistory();
    $("btnClearHistory").onclick = async () => {
      if (!confirm("Delete all saved detection history?")) return;
      await api("/api/history/clear", { method: "POST" }); this.refreshHistory();
    };
    $("btnResetStats").onclick = async () => {
      if (!confirm("Reset all session statistics and graphs?")) return;
      await api("/api/statistics/reset", { method: "POST" }); this.refreshStats();
    };
    this.refreshHistory(); this.refreshStats();
    setInterval(() => this.refreshStats(), 1000);
    Detection.poll();
  },
};
document.addEventListener("DOMContentLoaded", () => Dashboard.init());
