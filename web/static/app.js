const main = document.getElementById("main");
const list = document.getElementById("list");
const toastBox = document.getElementById("toast");
let recording = false;
let leave = () => {}; // stops timers, keys and audio of the current screen

function h(tag, props = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "color") el.style.setProperty("--c", `var(--s${v % 8})`);
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k in el && k !== "list") el[k] = v;
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  el.append(...kids.flat().filter((x) => x != null && x !== false));
  return el;
}

function toast(text) {
  toastBox.textContent = text;
  toastBox.classList.add("show");
  clearTimeout(toast.t);
  toast.t = setTimeout(() => toastBox.classList.remove("show"), 4500);
}

async function api(path, method = "GET", body, endpoint = "/api/meetings") {
  const raw = body instanceof Blob;
  let r;
  try {
    r = await fetch(endpoint + path, {
      method,
      headers: body && !raw ? { "Content-Type": "application/json" } : {},
      body: body && !raw ? JSON.stringify(body) : body,
    });
  } catch {
    throw Object.assign(new Error("Không kết nối được máy chủ. Kiểm tra cửa sổ chương trình còn mở không."), { offline: true });
  }
  if (r.status === 404 && endpoint === "/api/models") return ["v4"];
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(typeof e.detail === "string" ? e.detail : "Có lỗi xảy ra.");
  }
  return r.json();
}
const attempt = (f) => async (...a) => {
  try { return await f(...a); } catch (e) { toast(e.message); }
};

const clock = (s) => {
  s = Math.max(0, Math.floor(s || 0));
  const p = (n) => String(n).padStart(2, "0");
  return (s >= 3600 ? Math.floor(s / 3600) + ":" : "") + p(Math.floor((s % 3600) / 60)) + ":" + p(s % 60);
};
const STATUS = { receiving: "Chưa xử lý", queued: "Đang chờ", working: "Đang xử lý", failed: "Bị lỗi" };

const MODEL = { "v6+v4": "V6, đối chiếu bằng V4", v6: "Chỉ V6, nhanh hơn", v4: "Chỉ V4, bản cũ", base: "Whisper base" };

async function sidebar() {
  const rows = await api("").catch(() => []);
  const here = location.hash.slice(1);
  list.replaceChildren(...rows.map((m) => h("li", {},
    h("a", { href: "#" + m.id, "aria-current": m.id === here ? "page" : null }, m.title, h("br"),
      h("small", {}, new Date(m.date).toLocaleDateString("vi-VN") + " · " + (STATUS[m.status] || clock(m.duration)) + " · " + (m.model || "v4").toUpperCase())))));
}

/* ---------- New meeting ---------- */

async function upload(id, blob, from, done) {
  const part = 8 * 1024 * 1024;
  for (let at = 0; at < blob.size; at += part) {
    await api(`/${id}/audio?offset=${from + at}`, "PUT", blob.slice(at, at + part));
    done?.(Math.min(1, (at + part) / blob.size));
  }
}

function home(models) {
  if (!models.length) {
    main.replaceChildren(h("p", { className: "new" }, "Chưa cài mô hình nhận dạng. Hãy xem hướng dẫn chạy demo."));
    return;
  }
  const model = h("select", {}, models.map(value => h("option", { value }, MODEL[value])));
  const hint = h("p", { className: "model-hint", role: "status" });
  const explain = () => {
    hint.textContent = {
      "v6+v4": "V6 chép lời, V4 nghe lại lần hai để đặt dấu câu và tô vàng chỗ hai bản khác nhau.",
      v6: "Nhanh nhất. Dấu câu đặt theo khoảng nghỉ nên cần sửa nhiều hơn.",
      v4: "Mô hình cũ, dùng khi cần so sánh.",
      base: "Whisper base cần mạng để tải khoảng 139 MiB khi dùng lần đầu.",
    }[model.value];
  };
  model.onchange = explain;
  explain();
  const title = h("input", { placeholder: "Ví dụ: Họp giao ban phân xưởng", maxLength: 200 });
  const people = h("select", {}, h("option", { value: 0 }, "Không rõ"),
    [...Array(12)].map((_, i) => h("option", { value: i + 1 }, `${i + 1} người`)));
  const file = h("input", { type: "file", accept: "audio/*,video/*,.m4a,.amr,.wma,.opus", hidden: true, onchange: () => file.files[0] && send(file.files[0]) });

  const send = attempt(async (f) => {
    const m = await api("", "POST", { title: title.value || f.name.replace(/\.[^.]+$/, ""), speakers: people.value, model: model.value, source: f.name });
    const bar = h("i"), note = h("p", {}, "Đang chép tệp vào chương trình…");
    main.replaceChildren(h("div", { className: "new" }, h("h1", {}, m.title), note, h("div", { className: "bar" }, bar)));
    await upload(m.id, f, 0, (p) => { bar.style.width = p * 100 + "%"; });
    await api(`/${m.id}/start`, "POST");
    location.hash = m.id;
  });

  const drop = h("section", {
    className: "source",
    ondragover: (e) => { e.preventDefault(); drop.classList.add("over"); },
    ondragleave: () => drop.classList.remove("over"),
    ondrop: (e) => { e.preventDefault(); drop.classList.remove("over"); if (e.dataTransfer.files[0]) send(e.dataTransfer.files[0]); },
  },
    h("h2", {}, "Từ tệp ghi âm"),
    h("p", {}, "Kéo tệp vào đây hoặc chọn từ máy. Nhận MP3, M4A, WAV, MP4 và các định dạng phổ biến khác."),
    h("button", { className: "btn", onclick: () => file.click() }, "Chọn tệp"), file);

  main.replaceChildren(h("div", { className: "new" },
    h("div", {}, h("h1", {}, "Cuộc họp mới"),
      h("p", { className: "lead" }, "Chép lời trên máy, nghe lại từng đoạn và kiểm tra người nói trước khi xuất biên bản Word.")),
    h("div", { className: "fields" }, h("label", {}, "Tên cuộc họp", title), h("label", {}, "Số người nói", people),
      h("label", {}, "Mô hình nhận dạng", model), hint),
    h("div", { className: "sources" },
      h("section", { className: "source" }, h("h2", {}, "Từ micro"),
        h("p", {}, "Chỉ ghi khi mọi người đồng ý. Âm thanh được lưu trên máy trong lúc ghi."),
        h("button", { className: "btn primary", onclick: () => record(title.value, people.value, model.value) }, "Bắt đầu ghi âm")),
      drop)));
}

const record = attempt(async (title, speakers, model) => {
  if (recording) return;
  recording = true;
  let stream, m;
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error("Trình duyệt chỉ cho dùng micro khi mở bằng địa chỉ localhost.");
    stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: false, noiseSuppression: false, autoGainControl: true } })
      .catch((e) => { throw new Error(e.name === "NotFoundError" ? "Không tìm thấy micro nào." : "Chưa được phép dùng micro. Bấm biểu tượng bên trái thanh địa chỉ để cho phép."); });
    m = await api("", "POST", { title, speakers, model, source: "Micro" });
  } catch (e) {
    recording = false;
    stream?.getTracks().forEach((t) => t.stop());
    throw e;
  }
  const lock = await navigator.wakeLock?.request("screen").catch(() => null);
  const rec = new MediaRecorder(stream, { audioBitsPerSecond: 64000 });
  const queue = [];
  let sent = 0, busy = false, seconds = 0, tick = performance.now(), closed = false;

  const time = h("time", {}, "00:00"), state = h("p", { className: "state", role: "status" }, "Đang ghi âm");
  const canvas = h("canvas", { "aria-hidden": "true" });
  const pause = h("button", { className: "btn", onclick: () => (rec.state === "paused" ? rec.resume() : rec.pause()) }, "Tạm dừng");
  const stop = h("button", { className: "btn primary", onclick: () => rec.stop() }, "Dừng và tạo biên bản");
  main.replaceChildren(h("div", { className: "new" }, h("h1", {}, m.title),
    h("div", { className: "live" }, state, time, canvas, h("div", { className: "row" }, pause, stop))));

  async function drain() {
    if (busy) return;
    busy = true;
    while (queue.length) {
      try {
        await api(`/${m.id}/audio?offset=${sent}`, "PUT", queue[0]);
        sent += queue.shift().size;
        if (rec.state === "recording") state.textContent = "Đang ghi âm";
      } catch {
        state.textContent = "Chưa lưu được, đang thử lại. Đừng đóng trang này.";
        await new Promise((r) => setTimeout(r, 1500));
      }
    }
    busy = false;
    if (closed) finish();
  }
  const finish = async () => {
    if (!recording) return;
    recording = false;
    window.onbeforeunload = null;
    try { await api(`/${m.id}/start`, "POST"); } catch (e) { toast(e.message); }
    if (location.hash === "#" + m.id) route(); else location.hash = m.id;
  };
  rec.ondataavailable = (e) => { if (e.data.size) { queue.push(e.data); drain(); } };
  rec.onpause = () => { pause.textContent = "Ghi tiếp"; state.textContent = "Đang tạm dừng"; };
  rec.onresume = () => { pause.textContent = "Tạm dừng"; state.textContent = "Đang ghi âm"; };
  rec.onstop = () => {
    stop.disabled = pause.disabled = true;
    state.textContent = "Đang lưu phần cuối…";
    clearInterval(timer);
    stream.getTracks().forEach((t) => t.stop());
    ctx.close(); lock?.release();
    closed = true;
    drain();
  };
  const ctx = new AudioContext(), meter = ctx.createAnalyser(), data = new Float32Array(1024), levels = [];
  meter.fftSize = 1024;
  ctx.createMediaStreamSource(stream).connect(meter);
  const timer = setInterval(() => {
    const now = performance.now();
    if (rec.state === "recording") seconds += (now - tick) / 1000;
    tick = now;
    time.textContent = clock(seconds);
    meter.getFloatTimeDomainData(data);
    const rms = Math.sqrt(data.reduce((s, v) => s + v * v, 0) / data.length);
    levels.push(rec.state === "recording" ? Math.min(1, rms * 9) : 0);
    const w = (canvas.width = canvas.clientWidth), y = (canvas.height = 72), c = canvas.getContext("2d");
    c.fillStyle = "#0b5f59";
    levels.splice(0, Math.max(0, levels.length - Math.floor(w / 6)));
    levels.forEach((v, i) => c.fillRect(i * 6, y / 2 - Math.max(1, v * y / 2), 3, Math.max(2, v * y)));
  }, 100);
  window.onbeforeunload = (e) => e.preventDefault();
  rec.start(2000);
  sidebar();
});

/* ---------- Progress ---------- */

const STAGE = { load: "Đang mở mô hình", audio: "Đang đọc âm thanh", text: "Đang chép lời", check: "Đang nghe lại lần hai để đối chiếu", speakers: "Đang chia theo người nói" };

function waiting(m) {
  const remove = h("button", { className: "btn danger", onclick: () => removeMeeting(m) }, "Xóa cuộc họp");
  if (m.status === "receiving" || m.status === "failed") {
    const again = h("button", { className: "btn primary", onclick: attempt(async () => { await api(`/${m.id}/start`, "POST"); route(); }) },
      m.status === "failed" ? "Thử lại" : "Xử lý phần đã lưu");
    main.replaceChildren(h("div", { className: "new" }, h("h1", {}, m.title),
      h("p", {}, m.status === "failed" ? m.error : "Bản ghi bị ngắt giữa chừng. Phần đã lưu vẫn dùng được."),
      h("div", { className: "row" }, again, remove)));
    return;
  }
  const note = h("p", { role: "status" }), bar = h("i"), text = h("div", { className: "partial", hidden: true });
  main.replaceChildren(h("div", { className: "new" }, h("h1", {}, m.title), note, h("div", { className: "bar" }, bar), text, h("div", { className: "row" }, remove)));
  const show = () => {
    const line = m.status === "queued" ? "Đang chờ cuộc họp trước xử lý xong" : (STAGE[m.stage] || "Đang xử lý") + " · " + MODEL[m.model || "v4"];
    if (note.textContent !== line) note.textContent = line;
    bar.style.width = Math.round((m.progress || 0) * 100) + "%";
    if (m.partial && text.textContent !== m.partial) {
      const low = text.scrollHeight - text.scrollTop - text.clientHeight < 60;
      text.hidden = false; text.textContent = m.partial;
      if (low) text.scrollTop = text.scrollHeight;
    }
  };
  show();
  const poll = setInterval(async () => {
    try { m = await api("/" + m.id); } catch { return; }
    if (location.hash !== "#" + m.id) return;
    if (m.status === "queued" || m.status === "working") show(); else route();
  }, 1000);
  leave = () => clearInterval(poll);
}

const removeMeeting = attempt(async (m) => {
  if (!confirm(`Xóa "${m.title}" cùng bản ghi âm? Không thể khôi phục.`)) return;
  leave(); leave = () => {};
  await api("/" + m.id, "DELETE");
  location.hash = "";
  sidebar();
});

/* ---------- Editor ---------- */

// Which typed words are still the recognized ones? Longest common subsequence.
function kept(tokens, typed) {
  const n = tokens.length, k = typed.length, w = k + 1;
  const best = new Uint16Array((n + 1) * w);
  for (let i = n - 1; i >= 0; i--) for (let j = k - 1; j >= 0; j--) {
    best[i * w + j] = tokens[i].t === typed[j] ? best[(i + 1) * w + j + 1] + 1 : Math.max(best[(i + 1) * w + j], best[i * w + j + 1]);
  }
  const out = Array(k).fill(null);
  for (let i = 0, j = 0; i < n && j < k;) {
    if (tokens[i].t === typed[j]) out[j++] = tokens[i++];
    else if (best[(i + 1) * w + j] >= best[i * w + j + 1]) i++;
    else j++;
  }
  return out;
}

function editor(m) {
  const audio = new Audio(`/api/meetings/${m.id}/audio`);
  audio.preload = "metadata"; // an hour of sound is over 100 MB
  let until = null, picked = null, current = null, editing = null;
  const views = new Map(); // block id -> {el, spans}
  const patch = (body) => api("/" + m.id, "PATCH", body);
  const name = (s) => m.names[s] || `Người nói ${s + 1}`;

  function play(from, to = null) {
    audio.currentTime = Math.max(0, from); until = to;
    audio.play().catch(() => toast("Không phát được âm thanh."));
  }

  // Neighbouring uncertain words are one place to listen to.
  const places = () => {
    const out = [];
    for (const b of m.blocks) b.tokens.forEach((z, i) => {
      if (!z.low) return;
      const last = out.at(-1);
      if (last && last.b === b && last.to === i - 1) last.to = i; else out.push({ b, from: i, to: i });
    });
    return out;
  };

  function pick(b, from, to, listen = true) {
    clearPick();
    picked = { b, from, to };
    const spans = views.get(b.id).spans.slice(from, to + 1);
    spans.forEach((s) => s.classList.add("picked"));
    spans[0].scrollIntoView({ block: "center", behavior: "smooth" });
    if (listen) play(b.tokens[from].s - 1, b.tokens[to].e + 0.8);
    side();
  }
  function clearPick() {
    if (picked) views.get(picked.b.id)?.spans.forEach((s) => s.classList.remove("picked"));
    picked = null;
  }
  function next() {
    const all = places();
    if (!all.length) return;
    const at = picked ? [m.blocks.indexOf(picked.b), picked.to] : [-1, -1];
    const p = all.find((q) => { const i = m.blocks.indexOf(q.b); return i > at[0] || (i === at[0] && q.from > at[1]); }) || all[0];
    pick(p.b, p.from, p.to);
  }
  // What the second engine heard at this place, or null when it agreed.
  function second({ b, from, to }) {
    const part = b.tokens.slice(from, to + 1);
    if (!part.some((z) => "alt" in z)) return null;
    let t = part.map((z) => ("alt" in z ? z.alt : z.t)).filter(Boolean).join(" ");
    if (t && /^\p{Lu}/u.test(part[0].t)) t = t[0].toUpperCase() + t.slice(1);
    return t && t.replace(/[.,?!…:;]+$/, "") + part.at(-1).t.match(/[.,?!…:;]*$/)[0];
  }
  const swap = attempt(async () => {
    const heard = picked && second(picked);
    if (heard == null) return;
    const { b, from, to } = picked, t = b.tokens.map((z) => z.t);
    t.splice(from, to - from + 1, ...(heard ? [heard] : []));
    await change(b, { text: t.join(" ") });
    picked = null;
    // Go on from here, not from the top of the page.
    const p = places().find((q) => m.blocks.indexOf(q.b) > m.blocks.indexOf(b) || (q.b === b && q.from >= from)) || places()[0];
    if (p) pick(p.b, p.from, p.to); else side();
  });
  const sure = attempt(async () => {
    if (!picked) return;
    const { b, from, to } = picked, ids = [];
    for (let i = from; i <= to; i++) ids.push(i);
    await change(b, { sure: ids });
    picked = { b, from, to };
    if (places().length) next(); else { clearPick(); side(); toast("Đã nghe lại hết các chỗ chưa chắc."); }
  });

  async function change(b, body) {
    Object.assign(b, await api(`/${m.id}/blocks/${b.id}`, "PATCH", body));
    if (picked?.b === b) clearPick();
    draw(b); side(); lanes();
  }

  function edit(b) {
    if (editing) return editing.focus();
    const { el, words } = views.get(b.id);
    const before = b.tokens.map((z) => z.t).join(" ");
    const box = h("textarea", { value: before, rows: 2, spellcheck: false, "aria-label": "Sửa nội dung đoạn", oninput: grow, onkeydown: (e) => {
      if (e.key === "Enter") { e.preventDefault(); save(); }
      if (e.key === "Escape") { e.stopPropagation(); close(); }
    } });
    // A copy of the text behind the box carries the marks, updated on every key.
    const marks = h("div", { className: "marks", "aria-hidden": "true" });
    function grow() {
      box.style.height = "auto"; box.style.height = box.scrollHeight + 2 + "px";
      const parts = box.value.split(/(\s+)/), same = kept(b.tokens, parts.filter((x) => x.trim()));
      let i = 0;
      marks.replaceChildren(...parts.map((x) => {
        const z = x.trim() ? same[i++] : null;
        return z && (z.low || z.key) ? h("span", { className: [z.low && "low", z.key && "key"].filter(Boolean).join(" ") }, x) : x;
      }));
    }
    const at = picked?.b === b ? picked : null;
    const close = () => { editing = null; draw(b); };
    const save = attempt(async () => {
      const text = box.value.trim();
      if (text === before) return close();
      await change(b, { text });
      editing = null; draw(b);
    });
    const row = h("div", { className: "row" }, h("button", { className: "btn primary small", onclick: save }, "Lưu"),
      h("button", { className: "btn small", onclick: close }, "Bỏ sửa"),
      h("button", { className: "btn quiet small", onclick: () => play(b.start, b.end) }, "Nghe đoạn này"));
    words.replaceWith(h("div", {}, h("div", { className: "typing" }, marks, box), row));
    el.querySelector(".tools").hidden = true;
    editing = box;
    grow(); box.focus();
    if (at) { // start on the word being checked
      const from = b.tokens.slice(0, at.from).reduce((n, z) => n + z.t.length + 1, 0);
      const word = b.tokens.slice(at.from, at.to + 1).map((z) => z.t).join(" ");
      box.setSelectionRange(from, from + word.replace(/[.,?!…:;]+$/, "").length);
    }
  }

  function draw(b) {
    if (editing && views.get(b.id)?.el.contains(editing)) return;
    const spans = b.tokens.map((z, i) => h("span", {
      className: [z.low && "low", z.key && "key"].filter(Boolean).join(" "),
      title: z.src ? `Nghe được: ${z.src}` : z.low ? "Máy nghe chưa chắc" : "",
      onclick: () => { const p = z.low && places().find((q) => q.b === b && q.from <= i && i <= q.to); pick(b, p ? p.from : i, p ? p.to : i); },
    }, z.t));
    const words = h("p", { className: "words", ondblclick: () => edit(b) }, spans.flatMap((s) => [s, " "]));
    if (!spans.length) words.append(h("em", {}, "(đoạn trống, không đưa vào biên bản)"));
    const who = h("select", { "aria-label": "Người nói", onchange: attempt(() => change(b, { speaker: +who.value })) },
      Object.keys(m.names).map((k) => h("option", { value: k, selected: +k === b.speaker }, name(+k))));
    const mark = (tag, label) => h("button", { className: "btn quiet small", "aria-pressed": b.tag === tag, onclick: attempt(() => change(b, { tag: b.tag === tag ? "" : tag })) },
      b.tag === tag ? "Bỏ đánh dấu" : label);
    const el = h("section", { className: "block", color: b.speaker },
      h("div", { className: "head" }, who, h("button", { className: "time", title: "Nghe từ đây", onclick: () => play(b.start) }, clock(b.start)),
        b.tag && h("span", { className: "tag" }, b.tag === "task" ? "Việc cần làm" : "Kết luận"),
        h("div", { className: "tools" }, b.tag !== "task" && mark("decision", "Kết luận"), b.tag !== "decision" && mark("task", "Việc cần làm"),
          h("button", { className: "btn quiet small", onclick: () => edit(b) }, "Sửa"))),
      words);
    views.get(b.id)?.el.replaceWith(el);
    views.set(b.id, { el, spans, words });
    current = null;
    return el;
  }

  /* Right column */
  const review = h("section", { className: "card" });
  function side() {
    const n = places().length, heard = picked && second(picked);
    review.replaceChildren(h("h2", {}, "Cần nghe lại"),
      ...(n ? [
        h("div", { className: "row" }, h("span", { className: "count" }, n), h("span", {}, "chỗ máy nghe chưa chắc")),
        h("button", { className: "btn primary", onclick: next }, picked ? "Chỗ tiếp theo (N)" : "Nghe từng chỗ (N)"),
        picked && h("div", { className: "pair" }, h("button", { className: "btn", onclick: sure }, "Đúng rồi (Y)"), h("button", { className: "btn", onclick: () => edit(picked.b) }, "Sửa (E)")),
        heard != null && h("div", { className: "second" }, h("p", {}, heard ? "Lần nghe thứ hai:" : "Lần nghe thứ hai không có chữ này."),
          heard && h("strong", {}, heard), h("button", { className: "btn", onclick: swap }, heard ? "Dùng bản này (U)" : "Bỏ chữ này (U)")),
        h("p", {}, "Màu vàng không bắt hết lỗi. Nên nghe lại cả các số liệu gạch chân."),
      ].filter(Boolean) : [h("p", {}, "Không còn chỗ tô vàng. Nên nghe lại các số liệu gạch chân trước khi ký.")]));
  }
  const field = (key, label, type = "text") => {
    const box = h("input", { type, value: m[key] || "", onchange: attempt(async () => { m[key] = (await patch({ [key]: box.value }))[key]; box.value = m[key]; if (key === "title") sidebar(); }) });
    return label ? h("label", {}, label, box) : box;
  };
  const people = h("section", { className: "card" });
  function persons() {
    people.replaceChildren(h("h2", {}, "Người nói"), ...Object.keys(m.names).map((k) => {
      const box = h("input", { value: m.names[k], "aria-label": `Tên của ${m.names[k]}`, onchange: attempt(async () => {
        m.names = (await patch({ names: { [k]: box.value } })).names; persons(); m.blocks.forEach(draw);
      }) });
      return h("div", { className: "person", color: +k }, h("i"), box);
    }), h("button", { className: "btn small", onclick: attempt(async () => { m.names = (await patch({ add_speaker: true })).names; persons(); m.blocks.forEach(draw); }) }, "Thêm người"),
      h("p", {}, "Đặt trùng tên để gộp hai người thành một."));
  }

  /* Player */
  const pos = h("output", {}), playBtn = h("button", { className: "play", onclick: toggle }, "Phát");
  const seek = h("input", { type: "range", min: 0, max: m.duration, step: 0.1, value: 0, "aria-label": "Vị trí trong bản ghi", oninput: () => { until = null; audio.currentTime = +seek.value; } });
  const track = h("canvas");
  const speed = h("select", { "aria-label": "Tốc độ", onchange: () => { audio.playbackRate = +speed.value; } },
    [0.75, 1, 1.25, 1.5, 2].map((v) => h("option", { value: v, selected: v === 1 }, String(v).replace(".", ",") + "×")));
  function toggle() { until = null; audio.paused ? audio.play() : audio.pause(); }
  const jump = (d) => { until = null; audio.currentTime = Math.max(0, audio.currentTime + d); };
  const base = h("canvas"); // speakers and yellow marks, redrawn only when they change
  function lanes() {
    const r = devicePixelRatio || 1, w = (track.width = base.width = track.clientWidth * r), y = (track.height = base.height = track.clientHeight * r);
    const c = base.getContext("2d"), css = getComputedStyle(document.documentElement), k = w / m.duration;
    c.fillStyle = "#ffffff22"; c.fillRect(0, y * 0.3, w, y * 0.4);
    for (const b of m.blocks) {
      c.fillStyle = `color-mix(in srgb, ${css.getPropertyValue("--s" + (b.speaker % 8))}, white 42%)`;
      c.fillRect(b.start * k, y * 0.3, Math.max(1, (b.end - b.start) * k - 1), y * 0.4);
    }
    c.fillStyle = "#ffe08a";
    for (const p of places()) c.fillRect(p.b.tokens[p.from].s * k, y * 0.06, 2 * r, y * 0.18);
    cursor();
  }
  function cursor() {
    const c = track.getContext("2d"), w = track.width, r = devicePixelRatio || 1;
    if (!w || !base.width) return;
    c.clearRect(0, 0, w, track.height); c.drawImage(base, 0, 0);
    c.fillStyle = "#fff"; c.fillRect(Math.min(w - 2 * r, audio.currentTime * w / m.duration), 0, 2 * r, track.height);
  }
  function follow() {
    const t = audio.currentTime;
    if (until != null && t >= until) { audio.pause(); until = null; }
    pos.textContent = `${clock(t)} / ${clock(m.duration)}`;
    seek.value = t; cursor();
    const b = m.blocks.find((x) => t >= x.start && t < x.end + 0.3), v = b && views.get(b.id);
    const i = b ? b.tokens.findLastIndex((z) => z.s <= t) : -1, span = v?.spans[i];
    if (span === current) return;
    main.querySelector(".words .on")?.classList.remove("on");
    main.querySelector(".block.now")?.classList.remove("now");
    span?.classList.add("on"); v?.el.classList.add("now");
    current = span;
  }
  let frame;
  const loop = () => { follow(); if (!audio.paused) frame = setTimeout(loop, 70); };
  audio.onplay = () => { playBtn.textContent = "Dừng"; clearTimeout(frame); loop(); };
  audio.onpause = () => { playBtn.textContent = "Phát"; };
  audio.onseeked = follow;
  audio.onerror = () => toast("Không mở được bản ghi âm.");

  const keys = (e) => {
    if (e.target.matches("input:not([type=range],[type=checkbox]),textarea,select") || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key.toLowerCase();
    if (k === " " && !e.target.matches("button,input")) toggle();
    else if (k === "n") next();
    else if (k === "y") sure();
    else if (k === "u") swap();
    else if (k === "e" && picked) edit(picked.b);
    else if (k === "arrowleft" && !e.target.matches("input")) jump(-5);
    else if (k === "arrowright" && !e.target.matches("input")) jump(5);
    else return;
    e.preventDefault();
  };
  const resize = () => lanes();
  addEventListener("keydown", keys);
  addEventListener("resize", resize);
  leave = () => { audio.pause(); audio.removeAttribute("src"); clearTimeout(frame); removeEventListener("keydown", keys); removeEventListener("resize", resize); };

  const title = field("title"); title.setAttribute("aria-label", "Tên cuộc họp");
  main.replaceChildren(
    h("div", { className: "editor" },
      h("header", {}, title, h("button", { className: "btn quiet danger", onclick: () => removeMeeting(m) }, "Xóa"),
        h("a", { className: "btn primary", href: `/api/meetings/${m.id}/docx`, onclick: (e) => { if (editing) { e.preventDefault(); toast("Lưu đoạn đang sửa trước khi tải."); } } }, "Tải biên bản Word")),
      h("article", { className: "paper" }, m.notice && h("p", { className: "notice" }, m.notice), m.blocks.map(draw)),
      h("aside", {}, review, people,
        h("section", { className: "card" }, h("h2", {}, "Thông tin biên bản"), h("p", {}, MODEL[m.model || "v4"]), field("date", "Thời gian", "datetime-local"), field("place", "Địa điểm"), field("chair", "Chủ trì"), field("secretary", "Thư ký"), field("attendees", "Thành phần")))),
    h("div", { className: "player" }, playBtn, h("button", { onclick: () => jump(-5), "aria-label": "Lùi 5 giây" }, "−5s"), h("button", { onclick: () => jump(5), "aria-label": "Tới 5 giây" }, "+5s"),
      h("div", { className: "track" }, track, seek), pos, speed));
  side(); persons(); lanes(); follow();
}

/* ---------- Routing ---------- */

async function route() {
  if (recording) { toast("Đang ghi âm. Hãy dừng ghi trước khi chuyển trang."); return; }
  leave(); leave = () => {};
  const id = location.hash.slice(1);
  sidebar();
  try {
    if (!id) {
      const models = await api("", "GET", undefined, "/api/models");
      if (!location.hash.slice(1)) home(models);
      return;
    }
    const m = await api("/" + id);
    if (location.hash.slice(1) !== id) return;
    m.status === "ready" ? editor(m) : waiting(m);
  } catch (e) {
    main.replaceChildren(h("div", { className: "new" }, h("h1", {}, "Không mở được cuộc họp"), h("p", {}, e.message), h("div", { className: "row" }, h("a", { className: "btn", href: "#" }, "Về trang đầu"))));
  }
}
addEventListener("hashchange", route);
route();
