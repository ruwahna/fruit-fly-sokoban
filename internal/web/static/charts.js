// Grafik SVG untuk tab training. Gaya mengikuti grafik ilmiah standar:
// bingkai plot, grid tipis, tick bernomor, judul sumbu lengkap dengan satuan,
// dan legend (garis + marker) di dalam area plot. Setiap seri dibedakan oleh
// warna DAN bentuk marker, sehingga tetap terbaca tanpa mengandalkan warna saja.
(function (global) {
  "use strict";

  const W = 520, H = 270;
  const PAD = { l: 62, r: 18, t: 14, b: 52 };

  // Warna kontras tinggi di latar gelap (biru, merah, hijau, kuning).
  const COLORS = {
    blue: "#60a5fa",
    red: "#f87171",
    green: "#4ade80",
    amber: "#fbbf24",
  };
  const INK = "#e2e8f0";      // judul sumbu, teks legend
  const TICK_INK = "#cbd5e1"; // angka tick
  const FRAME = "#94a3b8";
  const GRID = "rgba(148,163,184,0.20)";

  function niceTicks(min, max, target) {
    if (!(max > min)) max = min + 1;
    const raw = (max - min) / (target || 5);
    const mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const norm = raw / mag;
    const step = (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 5 ? 5 : 10) * mag;
    const lo = Math.floor(min / step + 1e-9) * step;
    const hi = Math.ceil(max / step - 1e-9) * step;
    const ticks = [];
    for (let v = lo; v <= hi + step / 2; v += step) ticks.push(+v.toFixed(10));
    return { lo, hi, step, ticks };
  }

  function fmtTick(v, step) {
    if (step >= 1) return String(Math.round(v));
    const decimals = Math.min(4, Math.max(1, Math.ceil(-Math.log10(step))));
    return v.toFixed(decimals);
  }

  function esc(text) {
    return String(text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  }

  // Marker berongga agar titik yang saling menumpuk tetap terlihat.
  function marker(kind, x, y, s, color, width) {
    const common = `fill="none" stroke="${color}" stroke-width="${width}" stroke-linejoin="round" stroke-linecap="round"`;
    const f = (n) => n.toFixed(1);
    switch (kind) {
      case "circle":
        return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(s)}" ${common}/>`;
      case "triangle":
        return `<polygon points="${f(x)},${f(y - s)} ${f(x - s)},${f(y + s * 0.8)} ${f(x + s)},${f(y + s * 0.8)}" ${common}/>`;
      case "square":
        return `<rect x="${f(x - s)}" y="${f(y - s)}" width="${f(2 * s)}" height="${f(2 * s)}" ${common}/>`;
      case "diamond":
        return `<polygon points="${f(x)},${f(y - s * 1.2)} ${f(x + s * 1.2)},${f(y)} ${f(x)},${f(y + s * 1.2)} ${f(x - s * 1.2)},${f(y)}" ${common}/>`;
      case "asterisk": {
        const d = s * 0.75;
        return `<path d="M${f(x - s)} ${f(y)}H${f(x + s)}M${f(x)} ${f(y - s)}V${f(y + s)}M${f(x - d)} ${f(y - d)}L${f(x + d)} ${f(y + d)}M${f(x - d)} ${f(y + d)}L${f(x + d)} ${f(y - d)}" ${common}/>`;
      }
      default:
        return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(s)}" ${common}/>`;
    }
  }

  /**
   * opts:
   *   title      — teks aksesibilitas (aria-label)
   *   xLabel/yLabel — judul sumbu, sertakan satuan, mis. "Episode (ke-)"
   *   xDomain/yDomain — [min, max] mentah; dibulatkan ke tick yang rapi
   *   series     — [{ name, color, marker, line, markEvery, x: [], y: [] }]
   *                line=true menggambar garis; markEvery=0 berarti semua titik
   *   emptyText  — teks bila tidak ada data
   */
  function draw(svg, opts) {
    const series = opts.series || [];
    const hasData = series.some((s) => s.x.length > 0);

    const xd = hasData ? opts.xDomain : [0, 10];
    const yd = hasData ? opts.yDomain : [0, 10];
    const xs = niceTicks(xd[0], xd[1], 6);
    const ys = niceTicks(yd[0], yd[1], 5);
    const pw = W - PAD.l - PAD.r;
    const ph = H - PAD.t - PAD.b;
    const X = (v) => PAD.l + ((v - xs.lo) / (xs.hi - xs.lo)) * pw;
    const Y = (v) => H - PAD.b - ((v - ys.lo) / (ys.hi - ys.lo)) * ph;

    let out = "";

    // Grid + tick bernomor
    for (const t of xs.ticks) {
      const x = X(t);
      out += `<line x1="${x.toFixed(1)}" y1="${PAD.t}" x2="${x.toFixed(1)}" y2="${H - PAD.b}" stroke="${GRID}"/>`;
      out += `<line x1="${x.toFixed(1)}" y1="${H - PAD.b}" x2="${x.toFixed(1)}" y2="${H - PAD.b + 4}" stroke="${FRAME}"/>`;
      out += `<text x="${x.toFixed(1)}" y="${H - PAD.b + 18}" text-anchor="middle" fill="${TICK_INK}" font-size="12">${fmtTick(t, xs.step)}</text>`;
    }
    for (const t of ys.ticks) {
      const y = Y(t);
      const isZero = t === 0 && ys.lo < 0;
      out += `<line x1="${PAD.l}" y1="${y.toFixed(1)}" x2="${W - PAD.r}" y2="${y.toFixed(1)}" stroke="${isZero ? FRAME : GRID}" ${isZero ? 'stroke-dasharray="5 4"' : ""}/>`;
      out += `<line x1="${PAD.l - 4}" y1="${y.toFixed(1)}" x2="${PAD.l}" y2="${y.toFixed(1)}" stroke="${FRAME}"/>`;
      out += `<text x="${PAD.l - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" fill="${TICK_INK}" font-size="12">${fmtTick(t, ys.step)}</text>`;
    }

    // Seri data (dikliping ke area plot)
    const clipId = `clip-${svg.id}`;
    out += `<defs><clipPath id="${clipId}"><rect x="${PAD.l}" y="${PAD.t}" width="${pw}" height="${ph}"/></clipPath></defs>`;
    out += `<g clip-path="url(#${clipId})">`;
    const placed = []; // posisi titik, dipakai memilih sudut legend yang paling lengang
    for (const s of series) {
      const n = s.x.length;
      if (n === 0) continue; // tetap tampil di legend dengan jumlah 0
      if (s.line && n > 1) {
        const pts = s.x.map((xv, i) => `${X(xv).toFixed(1)},${Y(s.y[i]).toFixed(1)}`).join(" ");
        out += `<polyline fill="none" stroke="${s.color}" stroke-width="${s.lineWidth || 1.6}" stroke-linejoin="round" points="${pts}"/>`;
      }
      const stride = s.markEvery > 0 ? s.markEvery : Math.max(1, Math.ceil(n / 1200));
      const size = s.markSize || (n <= 80 ? 3.6 : 3);
      for (let i = 0; i < n; i += stride) {
        out += marker(s.marker, X(s.x[i]), Y(s.y[i]), size, s.color, 1.5);
      }
      if ((n - 1) % stride !== 0 && s.line) {
        out += marker(s.marker, X(s.x[n - 1]), Y(s.y[n - 1]), size, s.color, 1.5);
      }
      for (let i = 0; i < n; i += Math.max(1, Math.ceil(n / 400))) placed.push([X(s.x[i]), Y(s.y[i])]);
    }
    out += `</g>`;

    // Bingkai plot
    out += `<rect x="${PAD.l}" y="${PAD.t}" width="${pw}" height="${ph}" fill="none" stroke="${FRAME}"/>`;

    // Judul sumbu (dengan satuan)
    out += `<text x="${(PAD.l + pw / 2).toFixed(1)}" y="${H - 8}" text-anchor="middle" fill="${INK}" font-size="13.5" font-weight="600">${esc(opts.xLabel)}</text>`;
    const cy = PAD.t + ph / 2;
    out += `<text transform="rotate(-90 16 ${cy.toFixed(1)})" x="16" y="${cy.toFixed(1)}" text-anchor="middle" fill="${INK}" font-size="13.5" font-weight="600">${esc(opts.yLabel)}</text>`;

    if (!hasData) {
      out += `<text x="${(PAD.l + pw / 2).toFixed(1)}" y="${(PAD.t + ph / 2).toFixed(1)}" text-anchor="middle" fill="#94a3b8" font-size="14">${esc(opts.emptyText || "Belum ada data")}</text>`;
    } else {
      out += legend(series, placed, pw, ph);
    }

    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", opts.title || "Grafik");
    svg.innerHTML = out;
  }

  // Legend di dalam plot: kotak berisi contoh garis + marker dan nama seri.
  // Diletakkan di sudut yang paling sedikit menutupi data.
  function legend(series, placed, pw, ph) {
    const rowH = 19, padX = 10, padY = 8, sample = 30;
    const charW = 7.2;
    const labels = series.map((s) => (s.legendName || s.name));
    const textW = Math.max(...labels.map((t) => t.length)) * charW;
    const boxW = padX * 2 + sample + 8 + textW;
    const boxH = padY * 2 + rowH * series.length - 4;
    const m = 8;
    const corners = [
      { x: PAD.l + pw - boxW - m, y: PAD.t + ph - boxH - m }, // kanan bawah
      { x: PAD.l + m, y: PAD.t + ph - boxH - m },             // kiri bawah
      { x: PAD.l + pw - boxW - m, y: PAD.t + m },             // kanan atas
      { x: PAD.l + m, y: PAD.t + m },                         // kiri atas
    ];
    let best = corners[0], bestCount = Infinity;
    for (const c of corners) {
      let cnt = 0;
      for (const [px, py] of placed) {
        if (px >= c.x - 6 && px <= c.x + boxW + 6 && py >= c.y - 6 && py <= c.y + boxH + 6) cnt++;
      }
      if (cnt < bestCount) { bestCount = cnt; best = c; }
    }
    let g = `<rect x="${best.x.toFixed(1)}" y="${best.y.toFixed(1)}" width="${boxW.toFixed(1)}" height="${boxH}" rx="3" fill="#0d121b" fill-opacity="0.82" stroke="${FRAME}"/>`;
    series.forEach((s, i) => {
      const cy = best.y + padY + rowH * i + rowH / 2 - 2;
      const x0 = best.x + padX;
      if (s.line) {
        g += `<line x1="${x0}" y1="${cy}" x2="${x0 + sample}" y2="${cy}" stroke="${s.color}" stroke-width="${s.lineWidth || 1.6}"/>`;
      }
      g += marker(s.marker, x0 + sample / 2, cy, 4.2, s.color, 1.6);
      g += `<text x="${(x0 + sample + 8).toFixed(1)}" y="${(cy + 4.5).toFixed(1)}" fill="${INK}" font-size="12.5">${esc(labels[i])}</text>`;
    });
    return g;
  }

  // ---- Grafik spesifik project ----

  // Beri ruang 6% di atas (dan bawah) data agar marker di nilai ekstrem tidak
  // terpotong bingkai. keepLow=true mempertahankan batas bawah (mis. 0 langkah).
  function padDomain(lo, hi, keepLow) {
    const span = hi - lo || 1;
    return [keepLow ? lo : lo - span * 0.06, hi + span * 0.06];
  }

  function reward(svg, metrics) {
    const n = metrics.length;
    const eps = metrics.map((m, i) => m.episode || i + 1);
    const raw = metrics.map((m) => m.reward);
    const avg = raw.map((_, i) => {
      const slice = raw.slice(Math.max(0, i - 9), i + 1);
      return slice.reduce((a, b) => a + b, 0) / slice.length;
    });
    let best = -Infinity;
    const bestSoFar = raw.map((v) => (best = Math.max(best, v)));
    const k = Math.max(1, Math.floor(n / 12));
    draw(svg, {
      title: "Grafik reward per episode",
      xLabel: "Episode (ke-)",
      yLabel: "Reward per episode (poin)",
      xDomain: [0, Math.max(n, 2)],
      yDomain: padDomain(Math.min(...raw, 0), Math.max(...raw, 0)),
      emptyText: "Belum ada data training",
      series: n === 0 ? [] : [
        { name: "Reward episode", color: COLORS.red, marker: "circle", line: true, lineWidth: 1.2, markEvery: k, x: eps, y: raw },
        { name: "Rata-rata bergerak (10 ep)", color: COLORS.blue, marker: "asterisk", line: true, lineWidth: 2.2, markEvery: k, x: eps, y: avg },
        { name: "Reward terbaik sejauh ini", color: COLORS.green, marker: "triangle", line: true, lineWidth: 1.4, markEvery: k, x: eps, y: bestSoFar },
      ],
    });
  }

  function steps(svg, metrics) {
    const cats = [
      { key: "win", name: "Menang", color: COLORS.green, marker: "triangle" },
      { key: "deadlock", name: "Deadlock", color: COLORS.red, marker: "circle" },
      { key: "loop", name: "Loop", color: COLORS.amber, marker: "diamond" },
      { key: "timeout", name: "Timeout", color: COLORS.blue, marker: "asterisk" },
    ];
    const buckets = {};
    for (const c of cats) buckets[c.key] = { x: [], y: [] };
    metrics.forEach((m, i) => {
      const key = m.success ? "win" : m.deadlock ? "deadlock" : m.loop ? "loop" : "timeout";
      buckets[key].x.push(m.episode || i + 1);
      buckets[key].y.push(m.steps);
    });
    const series = cats
      .map((c) => ({
        name: c.name,
        legendName: `${c.name} (${buckets[c.key].x.length})`,
        color: c.color,
        marker: c.marker,
        line: false,
        markSize: metrics.length > 150 ? 2.6 : 3.4,
        x: buckets[c.key].x,
        y: buckets[c.key].y,
      }));
    draw(svg, {
      title: "Grafik jumlah langkah per episode berdasarkan hasil",
      xLabel: "Episode (ke-)",
      yLabel: "Langkah per episode (langkah)",
      xDomain: [0, Math.max(metrics.length, 2)],
      yDomain: padDomain(0, Math.max(...metrics.map((m) => m.steps), 10), true),
      emptyText: "Belum ada data training",
      series,
    });
  }

  global.FlyCharts = { draw, reward, steps, niceTicks, COLORS };
})(window);
