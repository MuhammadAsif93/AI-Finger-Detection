/* Chart.js charts fed by /api/statistics */
const Charts = {
  c: {},
  init() {
    Chart.defaults.color = "#94A3B8"; Chart.defaults.borderColor = "#2B3A55";
    const grid = { y: { beginAtZero: true, ticks: { precision: 0 } } };
    const mk = (id, cfg) => (this.c[id] = new Chart($(id), { ...cfg, options: { responsive: true, maintainAspectRatio: false, ...cfg.options } }));
    mk("chartDist", { type: "bar", data: { labels: [...Array(11).keys()], datasets: [{ label: "Detections", data: Array(11).fill(0), backgroundColor: "#6366F1", borderRadius: 6 }] }, options: { scales: grid, plugins: { legend: { display: false } } } });
    mk("chartActivity", { type: "line", data: { labels: [], datasets: [{ label: "Detections", data: [], borderColor: "#8B5CF6", backgroundColor: "rgba(139,92,246,.2)", fill: true, tension: .35 }] }, options: { scales: grid, plugins: { legend: { display: false } } } });
    mk("chartFreq", { type: "bar", data: { labels: [], datasets: [{ label: "Times detected", data: [], backgroundColor: "#22C55E", borderRadius: 6 }] }, options: { indexAxis: "y", scales: { x: { beginAtZero: true, ticks: { precision: 0 } } }, plugins: { legend: { display: false } } } });
    mk("chartSession", { type: "doughnut", data: { labels: ["One hand", "Two hands"], datasets: [{ data: [0, 0], backgroundColor: ["#6366F1", "#22C55E"], borderWidth: 0 }] }, options: { plugins: { legend: { position: "bottom" } } } });
  },
  update(s) {
    const set = (id, labels, data) => { const ch = this.c[id]; if (labels) ch.data.labels = labels; ch.data.datasets[0].data = data; ch.update("none"); };
    set("chartDist", null, s.distribution);
    set("chartActivity", s.activity.labels, s.activity.values);
    set("chartFreq", s.top.map((t) => t.label + (t.label === "1" ? " finger" : " fingers")), s.top.map((t) => t.times));
    set("chartSession", null, [s.hands_split.one, s.hands_split.two]);
  },
};
