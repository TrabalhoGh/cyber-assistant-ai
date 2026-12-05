"use strict";

const base = document.body.dataset.api + "/tickets";
const form = document.querySelector("#new-ticket");
const queue = document.querySelector("#queue");
const feedback = document.querySelector("#queue-feedback");
const submitFeedback = document.querySelector("#submit-feedback");
const preview = document.querySelector("#preview");
const previous = document.querySelector("#previous");
const next = document.querySelector("#next");
const refresh = document.querySelector("#refresh");
const pageSize = 20;
let offset = 0;
let loadId = 0;

const statuses = {
  classified: "Classificado", pending_review: "Aguardando revisão",
  in_progress: "Em atendimento", resolved: "Resolvido", failed: "Falhou",
};
const categories = {
  financial: "Financeiro", technical_support: "Suporte técnico",
  cancellation: "Cancelamento", account_access: "Acesso à conta", general: "Geral",
};
const priorities = { low: "Baixa", medium: "Média", high: "Alta", critical: "Crítica" };

async function api(path, method = "GET", payload) {
  const response = await fetch(base + path, {
    method,
    headers: payload ? { "Content-Type": "application/json" } : undefined,
    body: payload ? JSON.stringify(payload) : undefined,
  });
  if (!response.ok) {
    if (response.status === 422) throw new Error("Confira os dados informados.");
    if (response.status === 404) throw new Error("Chamado não encontrado.");
    throw new Error("O servidor não concluiu a operação.");
  }
  return response.json();
}

function element(tag, value, className) {
  const node = document.createElement(tag);
  node.textContent = value;
  if (className) node.className = className;
  return node;
}

function classification(ticket) {
  const review = ticket.requires_human_review ? " · Revisão humana indicada" : "";
  return categories[ticket.category] + " · Prioridade " + priorities[ticket.priority] + review;
}

function renderTicket(ticket) {
  const row = element("li", "");
  const details = element("details", "");
  const summary = element("summary", ticket.message.slice(0, 95));
  const status = element("p", statuses[ticket.status], "meta");
  const label = element("label", "Status");
  const select = document.createElement("select");
  select.id = "status-" + ticket.id;
  label.htmlFor = select.id;
  for (const [value, title] of Object.entries(statuses)) {
    const option = element("option", title);
    option.value = value;
    select.append(option);
  }
  select.value = ticket.status;
  const updateFeedback = element("p", "");
  updateFeedback.setAttribute("role", "status");
  select.addEventListener("change", async () => {
    select.disabled = true;
    try {
      const updated = await api("/" + ticket.id + "/status", "PATCH", { status: select.value });
      ticket.status = updated.status;
      status.textContent = statuses[updated.status];
      updateFeedback.textContent = "Status atualizado.";
    } catch (error) {
      select.value = ticket.status;
      updateFeedback.textContent = error.message;
    } finally {
      select.disabled = false;
    }
  });
  details.append(summary, status, element("p", classification(ticket), "meta"),
    element("p", ticket.message, "message"), element("h3", "Resposta sugerida"),
    element("p", ticket.suggested_response, "message"), label, select, updateFeedback);
  row.append(details);
  return row;
}

async function loadQueue(pageOffset = offset) {
  const id = ++loadId;
  previous.disabled = next.disabled = refresh.disabled = true;
  feedback.textContent = "Carregando chamados…";
  try {
    const tickets = await api("?offset=" + pageOffset + "&limit=" + (pageSize + 1));
    if (id !== loadId) return;
    offset = pageOffset;
    queue.replaceChildren(...tickets.slice(0, pageSize).map(renderTicket));
    feedback.textContent = tickets.length ? "Página " + (offset / pageSize + 1) : "Nenhum chamado nesta página.";
    next.disabled = tickets.length <= pageSize;
  } catch (error) {
    if (id === loadId) feedback.textContent = error.message;
  } finally {
    if (id === loadId) {
      previous.disabled = offset === 0;
      refresh.disabled = false;
    }
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = form.elements.message.value.trim();
  if (message.length < 5) {
    submitFeedback.textContent = "Digite uma mensagem com pelo menos cinco caracteres.";
    return;
  }
  const previewOnly = event.submitter?.value === "preview";
  const controls = [...form.querySelectorAll("button")];
  controls.forEach((control) => { control.disabled = true; });
  form.elements.message.readOnly = true;
  preview.hidden = true;
  submitFeedback.textContent = "Classificando…";
  try {
    const ticket = await api(previewOnly ? "/classify" : "", "POST", { message });
    if (previewOnly) {
      preview.replaceChildren(element("p", classification(ticket), "meta"),
        element("p", ticket.suggested_response, "message"));
      preview.hidden = false;
      submitFeedback.textContent = "Prévia concluída.";
    } else {
      form.reset();
      submitFeedback.textContent = "Chamado registrado.";
      await loadQueue(0);
    }
  } catch (error) {
    submitFeedback.textContent = error.message;
  } finally {
    form.elements.message.readOnly = false;
    controls.forEach((control) => { control.disabled = false; });
  }
});

refresh.addEventListener("click", () => loadQueue());
previous.addEventListener("click", () => loadQueue(offset - pageSize));
next.addEventListener("click", () => loadQueue(offset + pageSize));
loadQueue();
