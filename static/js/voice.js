/* Web Speech API announcements */
const Voice = {
  enabled: true, volume: 1, voiceName: "", last: "",
  supported: "speechSynthesis" in window,
  unlock() { if (this.supported) speechSynthesis.getVoices(); },
  populate() {
    if (!this.supported) return;
    const en = speechSynthesis.getVoices().filter((v) => v.lang.toLowerCase().startsWith("en"));
    $("voiceSelect").innerHTML = en.map((v) => `<option value="${v.name}">${v.name}</option>`).join("") || "<option>Default</option>";
    if (this.voiceName && en.some((v) => v.name === this.voiceName)) $("voiceSelect").value = this.voiceName;
    else if (en.length) this.voiceName = en[0].name;
  },
  speak(text) {
    this.last = text;
    if (!this.enabled || !this.supported) return;
    speechSynthesis.cancel();                        // drop outdated announcements
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-US"; u.volume = this.volume;
    const v = speechSynthesis.getVoices().find((x) => x.name === this.voiceName);
    if (v) u.voice = v;
    speechSynthesis.speak(u);
  },
  announce(gestureName) { this.speak(gestureName + " Detected"); },
  save() {
    api("/api/voice/settings", { method: "POST", body: JSON.stringify({ enabled: this.enabled, volume: this.volume, voice: this.voiceName }) }).catch(() => {});
  },
  async init() {
    if (!this.supported) { $("voiceNote").classList.remove("d-none"); }
    try {
      const s = await api("/api/voice/settings");
      this.enabled = s.enabled; this.volume = s.volume; this.voiceName = s.voice;
    } catch (e) {}
    $("voiceToggle").checked = this.enabled; $("voiceState").textContent = this.enabled ? "ON" : "OFF";
    $("volume").value = this.volume;
    this.populate();
    if (this.supported) speechSynthesis.onvoiceschanged = () => this.populate();
    $("voiceToggle").onchange = (e) => {
      this.enabled = e.target.checked; $("voiceState").textContent = this.enabled ? "ON" : "OFF";
      if (!this.enabled && this.supported) speechSynthesis.cancel();
      this.save();
    };
    $("volume").oninput = (e) => { this.volume = parseFloat(e.target.value); };
    $("volume").onchange = () => this.save();
    $("voiceSelect").onchange = (e) => { this.voiceName = e.target.value; this.save(); };
    $("btnRepeat").onclick = () => this.last && this.speak(this.last);
  },
};
