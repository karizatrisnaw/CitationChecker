(function () {
  var BARIS_KOSONG = 16;

  function tampilKarakter(ch) {
    if (ch === " " || ch === "\t") return "spasi";
    if (ch === "\n") return "↵";
    return ch;
  }

  function barisKosong() {
    return "<tr><td>&nbsp;</td><td></td><td></td><td></td><td></td></tr>";
  }

  function isiTabelKosong(tbody, n) {
    var html = "";
    for (var i = 0; i < n; i++) html += barisKosong();
    tbody.innerHTML = html;
  }


  function padKosong(tbody) {
    var n = tbody.children.length;
    var html = "";
    for (var i = n; i < BARIS_KOSONG; i++) html += barisKosong();
    if (html) tbody.insertAdjacentHTML("beforeend", html);
    var wrap = tbody.closest(".tabel-wrap");
    if (wrap) {
      if (tbody.children.length > BARIS_KOSONG) wrap.classList.add("scroll");
      else wrap.classList.remove("scroll");
    }
  }


  function gulirKeAkhir(tbody) {
    var last = tbody.querySelector("tr.akhir-ok, tr.akhir-bad");
    if (last) last.scrollIntoView({ block: "nearest", inline: "nearest" });
  }

  function setPill(el, diterima) {
    el.hidden = false;
    el.className = "pill " + (diterima ? "ok" : "bad");
    el.textContent = diterima ? "Diterima" : "Ditolak";
  }

  function sembunyiPill(el) {
    el.hidden = true;
    el.className = "pill";
    el.textContent = "";
  }

  function gambarJejak(tbody, jejak, diterima, deadState) {
    var firstDead = -1;
    jejak.forEach(function (j, idx) {
      if (firstDead < 0 && deadState && j.ke === deadState) firstDead = idx;
    });
    jejak.forEach(function (j, idx) {
      var tr = document.createElement("tr");
      var kelas = [];
      if (idx === firstDead) kelas.push("masuk-dead");
      if (jejak.length && idx === jejak.length - 1) {
        kelas.push(diterima ? "akhir-ok" : "akhir-bad");
      }
      if (kelas.length) tr.className = kelas.join(" ");
      tr.innerHTML =
        "<td>" +
        j.langkah +
        "</td><td class='karakter'>" +
        escapeHtml(tampilKarakter(j.karakter)) +
        "</td><td>" +
        escapeHtml(j.simbol) +
        "</td><td>" +
        j.dari +
        "</td><td>" +
        j.ke +
        "</td>";
      tbody.appendChild(tr);
    });
  }

  function renderSitasi(data) {
    var tbody = document.getElementById("jejak-sitasi");
    var pill = document.getElementById("status-sitasi");
    tbody.innerHTML = "";
    if (!data || !data.hasil) {
      isiTabelKosong(tbody, BARIS_KOSONG);
      sembunyiPill(pill);
      return;
    }
    var banyak = data.hasil.length > 1;
    data.hasil.forEach(function (item, idx) {
      if (banyak) {
        var head = document.createElement("tr");
        head.className = "bagian";
        var td = document.createElement("td");
        td.colSpan = 5;
        td.textContent =
          "Kalimat " +
          (idx + 1) +
          ": " +
          (item.teks === "" ? "(kosong)" : item.teks);
        head.appendChild(td);
        tbody.appendChild(head);
      }
      gambarJejak(tbody, item.jejak || [], item.diterima, "q1");
    });
    padKosong(tbody);
    gulirKeAkhir(tbody);
    var semua =
      data.ringkasan && data.ringkasan.jumlah > 0
        ? data.ringkasan.ditolak === 0
        : false;
    setPill(pill, semua);
  }

  function renderDapus(data) {
    var tbody = document.getElementById("jejak-dapus");
    var pill = document.getElementById("status-dapus");
    tbody.innerHTML = "";
    if (!data || !data.jejak) {
      isiTabelKosong(tbody, BARIS_KOSONG);
      sembunyiPill(pill);
      return;
    }
    gambarJejak(tbody, data.jejak, !!data.diterima, "q1");
    padKosong(tbody);
    gulirKeAkhir(tbody);
    setPill(pill, !!data.diterima);
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function kirim(url, teks, lalu) {
    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ teks: teks }),
    })
      .then(function (res) {
        if (!res.ok) throw new Error("Gagal memeriksa teks.");
        return res.json();
      })
      .then(lalu)
      .catch(function (err) {
        alert(err.message);
      });
  }

  var areaSitasi = document.getElementById("teks-sitasi");
  var areaDapus = document.getElementById("teks-dapus");
  var jejakSitasi = document.getElementById("jejak-sitasi");
  var jejakDapus = document.getElementById("jejak-dapus");

  isiTabelKosong(jejakSitasi, BARIS_KOSONG);
  isiTabelKosong(jejakDapus, BARIS_KOSONG);

  document.getElementById("cek-sitasi").addEventListener("click", function () {
    kirim("/api/sitasi", areaSitasi.value, renderSitasi);
  });
  document.getElementById("cek-dapus").addEventListener("click", function () {
    kirim("/api/dapus", areaDapus.value, renderDapus);
  });
  document.getElementById("hapus-sitasi").addEventListener("click", function () {
    areaSitasi.value = "";
    isiTabelKosong(jejakSitasi, BARIS_KOSONG);
    sembunyiPill(document.getElementById("status-sitasi"));
  });
  document.getElementById("hapus-dapus").addEventListener("click", function () {
    areaDapus.value = "";
    isiTabelKosong(jejakDapus, BARIS_KOSONG);
    sembunyiPill(document.getElementById("status-dapus"));
  });
})();
