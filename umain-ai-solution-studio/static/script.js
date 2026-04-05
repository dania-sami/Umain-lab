const form = document.getElementById('analysisForm');
const summaryContent = document.getElementById('summaryContent');
const agentGrid = document.getElementById('agentGrid');
const confidenceMetric = document.getElementById('confidenceMetric');
const approachMetric = document.getElementById('approachMetric');
const sampleBtn = document.getElementById('sampleBtn');

sampleBtn.addEventListener('click', () => {
  form.client_name.value = 'Nordic Retail Group';
  form.industry.value = 'Retail';
  form.challenge.value = 'Customer support teams spend too much time answering repetitive questions about product availability, return policies, and account issues across chat and email.';
  form.data_sources.value = 'Zendesk tickets, policy PDFs, CRM notes, product catalog, website FAQ';
  form.success_metric.value = 'Reduce manual handling time by 30 percent';
  form.risk_tolerance.value = 'medium';
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(form).entries());

  summaryContent.innerHTML = '<div class="pill">Running agent analysis</div>';
  agentGrid.innerHTML = '';
  confidenceMetric.textContent = '--%';
  approachMetric.textContent = 'Analyzing';

  try {
    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    renderSummary(data);
    renderAgents(data.agents);
  } catch (error) {
    summaryContent.innerHTML = '<p class="placeholder">Something went wrong while running the analysis. Please try again.</p>';
  }
});

function renderSummary(data) {
  confidenceMetric.textContent = `${data.confidence}%`;
  approachMetric.textContent = data.recommended_decision;

  summaryContent.innerHTML = `
    <div class="summary-title fade-in">
      <span class="pill">${data.overview.industry}</span>
      <strong>${data.recommended_decision}</strong>
    </div>
    <p class="fade-in">This solution review for <strong>${data.overview.client_name}</strong> indicates that the strongest path is to combine a clear business workflow with controlled AI usage, confidence-aware UX, and measurable delivery milestones.</p>
    <div class="metric-list fade-in">
      <div class="metric-row"><span>Client brief</span><strong>${escapeHtml(data.overview.challenge)}</strong></div>
      <div class="metric-row"><span>Confidence</span><strong>${data.confidence}%</strong></div>
    </div>
  `;
}

function renderAgents(agents) {
  agentGrid.innerHTML = '';

  agents.forEach((agent) => {
    const card = document.createElement('article');
    card.className = 'agent-card fade-in';

    if (agent.agent === 'Discovery Agent') {
      card.innerHTML = `
        <h3>${agent.agent}</h3>
        <p>${agent.summary}</p>
        <p><strong>${agent.suitability.verdict}</strong> · ${agent.suitability.confidence}% confidence</p>
        <p>${agent.suitability.why}</p>
        <ul>${agent.needs.map((n) => `<li>${escapeHtml(n)}</li>`).join('')}</ul>
      `;
    } else if (agent.agent === 'Architecture Agent') {
      card.innerHTML = `
        <h3>${agent.agent}</h3>
        <ul>
          <li><strong>Ingestion:</strong> ${escapeHtml(agent.recommended_stack.ingestion)}</li>
          <li><strong>Processing:</strong> ${escapeHtml(agent.recommended_stack.processing)}</li>
          <li><strong>Application:</strong> ${escapeHtml(agent.recommended_stack.application)}</li>
          <li><strong>Monitoring:</strong> ${escapeHtml(agent.recommended_stack.monitoring)}</li>
        </ul>
      `;
    } else if (agent.agent === 'UX & Risk Agent') {
      card.innerHTML = `
        <h3>${agent.agent}</h3>
        <p>${agent.ux_note}</p>
        <ul>${agent.top_risks.map((r) => `<li><strong>${escapeHtml(r.title)}:</strong> ${escapeHtml(r.mitigation)}</li>`).join('')}</ul>
      `;
    } else {
      card.innerHTML = `
        <h3>${agent.agent}</h3>
        <ul>${agent.roadmap.map((r) => `<li><strong>${escapeHtml(r.phase)}:</strong> ${escapeHtml(r.goal)} · ${escapeHtml(r.duration)}</li>`).join('')}</ul>
        <p><strong>Suggested metrics</strong></p>
        <ul>${agent.success_metrics.map((m) => `<li>${escapeHtml(m)}</li>`).join('')}</ul>
      `;
    }

    agentGrid.appendChild(card);
  });
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}
