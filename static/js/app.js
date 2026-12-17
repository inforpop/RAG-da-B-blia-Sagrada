let aba = "classico", grafico = null, graficoGrover = null;
const $ = (s) => document.querySelector(s);

fetch("/api/estatisticas").then(r => r.json()).then(d => {
  $("#k-vocab").textContent = d.vocabulario.toLocaleString("pt-BR");
  $("#k-qubits").textContent = d.qubits;
});

document.querySelectorAll(".aba").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".aba").forEach(x => x.classList.remove("ativa"));
  b.classList.add("ativa");
  aba = b.dataset.aba;
  document.body.classList.toggle("modo-quantico", aba === "quantico");
  document.querySelectorAll(".so-quantico").forEach(e => e.hidden = aba !== "quantico");
  document.querySelectorAll(".so-classico").forEach(e => e.hidden = aba !== "classico");
  $("#painel").hidden = true;
  if ($("#pergunta").value.trim()) consultar();
}));

document.querySelectorAll(".chip").forEach(c => c.addEventListener("click", () => {
  $("#pergunta").value = c.textContent; consultar();
}));
$("#form-busca").addEventListener("submit", e => { e.preventDefault(); consultar(); });

async function consultar() {
  const corpo = {
    pergunta: $("#pergunta").value, k: +$("#k").value,
    testamento: $("#testamento").value, shots: +$("#shots").value,
  };
  $("#texto-resposta").textContent = "Consultando…";
  $("#painel").hidden = false;
  const r = await fetch(`/api/${aba}`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo),
  });
  const d = await r.json();
  if (d.erro) { $("#texto-resposta").textContent = d.erro; $("#lista").innerHTML = ""; return; }
  render(d);
}

function render(d) {
  $("#texto-resposta").textContent = d.resposta.texto;
  $("#gerador").textContent = "· " + d.resposta.gerador;
  $("#meta").textContent = `${d.metodo} · recuperação em ${d.tempo_ms} ms`;
  $("#lista").innerHTML = d.resultados.map(v =>
    `<li><span class="ref">${v.referencia}</span> <span class="score">(${aba === "quantico"
      ? "fidelidade " + v.score + " · exata " + v.fidelidade_exata : "cosseno " + v.score})</span><br>${v.texto}</li>`
  ).join("") || "<li>Nenhum versículo encontrado.</li>";

  const cor = aba === "quantico" ? "#5b2c83" : "#1f3a68";
  $("#titulo-grafico").textContent = aba === "quantico" ? "📊 Fidelidade estimada (SWAP test)" : "📊 Relevância (cosseno)";
  if (grafico) grafico.destroy();
  grafico = new Chart($("#grafico"), {
    type: "bar",
    data: { labels: d.resultados.map(v => v.referencia),
            datasets: [{ label: aba === "quantico" ? "Fidelidade" : "Cosseno", data: d.resultados.map(v => v.score), backgroundColor: cor }] },
    options: { indexAxis: "y", plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true } } },
  });

  if (aba === "quantico") {
    const g = d.grover;
    $("#grover-info").textContent =
      `${g.n_qubits} qubits · ${g.iteracoes} iteração(ões) · marcados: ${g.marcados.join(", ")} · ` +
      `P(sucesso) ${(g.prob_sucesso * 100).toFixed(1)}% vs. ${(g.prob_classica * 100).toFixed(1)}% sem Grover`;
    if (graficoGrover) graficoGrover.destroy();
    graficoGrover = new Chart($("#grafico-grover"), {
      type: "bar",
      data: { labels: g.candidatos, datasets: [
        { label: "Antes (superposição uniforme)", data: g.historico[0], backgroundColor: "#c9bfa6" },
        { label: "Depois do Grover", data: g.probabilidades_finais, backgroundColor: "#5b2c83" },
      ] },
      options: { scales: { y: { beginAtZero: true, max: 1, title: { display: true, text: "Probabilidade de medição" } } } },
    });
    $("#circuito").textContent = d.circuito;
    $("#quantico-info").textContent =
      `${d.qubits_estado} qubits por estado · ${d.qubits_total_swap} qubits no SWAP test · ${d.shots} shots · ` +
      `variância explicada pela LSA: ${(d.variancia_explicada * 100).toFixed(1)}%`;
  }
}
