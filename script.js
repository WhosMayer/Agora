const STORAGE_KEY = "agora-sesiones-v1";
const $ = (selector, context = document) => context.querySelector(selector);
const $$ = (selector, context = document) => [...context.querySelectorAll(selector)];

const initialSessions = [
  {
    id: "inicial-1",
    ficha: "2845001",
    docente: "Ana Torres",
    ambiente: "A-101",
    fecha: "2026-10-22",
    inicio: "08:00",
    fin: "10:00",
    reciente: false
  },
  {
    id: "inicial-2",
    ficha: "2845003",
    docente: "Carolina Ruiz",
    ambiente: "B-202",
    fecha: "2026-10-20",
    inicio: "14:00",
    fin: "16:00",
    reciente: false
  }
];

let sessions = loadSessions();

function loadSessions() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY));
    return Array.isArray(stored) ? stored : structuredClone(initialSessions);
  } catch {
    return structuredClone(initialSessions);
  }
}

function saveSessions() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
}

function routeTo(route, updateHash = true) {
  const validRoute = ["inicio", "programar", "calendario", "carga"].includes(route) ? route : "inicio";
  $$("[data-view]").forEach((view) => { view.hidden = view.dataset.view !== validRoute; });
  $$('[data-route]').forEach((link) => {
    const active = link.dataset.route === validRoute;
    link.classList.toggle("active", active);
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  if (updateHash) history.replaceState(null, "", `#${validRoute}`);
  document.body.classList.remove("menu-open");
  $("#menuButton").setAttribute("aria-expanded", "false");
  window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  renderAll();
  requestAnimationFrame(() => $("#main-content").focus({ preventScroll: true }));
}

$$('[data-route]').forEach((link) => link.addEventListener("click", (event) => {
  event.preventDefault();
  routeTo(link.dataset.route);
}));

$$('[data-go]').forEach((button) => button.addEventListener("click", () => routeTo(button.dataset.go)));

$("#menuButton").addEventListener("click", () => {
  const open = document.body.classList.toggle("menu-open");
  $("#menuButton").setAttribute("aria-expanded", String(open));
});

function dateParts(dateString) {
  const date = new Date(`${dateString}T12:00:00`);
  return {
    day: new Intl.DateTimeFormat("es-CO", { day: "2-digit" }).format(date),
    month: new Intl.DateTimeFormat("es-CO", { month: "short" }).format(date).replace(".", "").toUpperCase(),
    full: new Intl.DateTimeFormat("es-CO", { day: "2-digit", month: "long", year: "numeric" }).format(date)
  };
}

function sessionTitle(session) {
  const program = {
    "2845001": "Análisis y desarrollo de software",
    "2845002": "Gestión administrativa",
    "2845003": "Producción multimedia"
  };
  return program[session.ficha] || `Ficha ${session.ficha}`;
}

function renderHome() {
  $("#metricSessions").textContent = sessions.length;
  $("#metricTeachers").textContent = new Set(sessions.map((item) => item.docente)).size;
  $("#metricRooms").textContent = new Set(sessions.map((item) => item.ambiente)).size;

  const list = $("#upcomingSessions");
  list.replaceChildren();
  const ordered = [...sessions].sort((a, b) => `${a.fecha}${a.inicio}`.localeCompare(`${b.fecha}${b.inicio}`));
  if (!ordered.length) {
    list.innerHTML = '<p class="empty-state">Aún no hay sesiones programadas.</p>';
    return;
  }

  ordered.slice(0, 4).forEach((session) => {
    const parts = dateParts(session.fecha);
    const row = document.createElement("article");
    row.className = "session-row";
    row.innerHTML = `
      <div class="date-badge"><span><strong>${parts.day}</strong><small>${parts.month}</small></span></div>
      <div class="session-main"><strong>${sessionTitle(session)}</strong><small>${session.docente} · ${session.ambiente}</small></div>
      <span class="time-pill">${session.inicio} - ${session.fin}</span>`;
    list.append(row);
  });
}

const fieldIds = ["ficha", "docente", "ambiente", "fecha", "inicio", "fin"];

function clearErrors() {
  fieldIds.forEach((id) => {
    const input = $(`#${id}`);
    input.removeAttribute("aria-invalid");
    $(`#${id}Error`).textContent = "";
  });
  $("#errorSummary").hidden = true;
  $("#errorSummary").replaceChildren();
}

function showErrors(errors) {
  const summary = $("#errorSummary");
  summary.replaceChildren();
  const title = document.createElement("strong");
  title.textContent = "No se guardó la sesión. Revisa lo siguiente:";
  const list = document.createElement("ul");
  errors.forEach(({ field, message }) => {
    const input = $(`#${field}`);
    input.setAttribute("aria-invalid", "true");
    $(`#${field}Error`).textContent = message;
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = `#${field}`;
    link.textContent = message;
    link.addEventListener("click", (event) => {
      event.preventDefault();
      input.focus();
    });
    item.append(link);
    list.append(item);
  });
  summary.append(title, list);
  summary.hidden = false;
  summary.focus();
}

function overlap(first, second) {
  return first.fecha === second.fecha && first.inicio < second.fin && first.fin > second.inicio;
}

function validateSession(data) {
  const missingMessages = {
    ficha: "Selecciona la ficha que recibirá la sesión.",
    docente: "Selecciona el docente responsable.",
    ambiente: "Selecciona el ambiente de formación.",
    fecha: "Selecciona la fecha de la sesión.",
    inicio: "Indica la hora de inicio.",
    fin: "Indica la hora de finalización."
  };
  const errors = [];
  fieldIds.forEach((field) => {
    if (!data[field]) errors.push({ field, message: missingMessages[field] });
  });

  if (data.inicio && data.fin && data.fin <= data.inicio) {
    errors.push({ field: "fin", message: "La hora final debe ser posterior al inicio." });
  }

  if (!errors.length) {
    const conflicting = sessions.find((session) => overlap(data, session) && (
      session.ficha === data.ficha || session.docente === data.docente || session.ambiente === data.ambiente
    ));
    if (conflicting) {
      const matches = [];
      if (conflicting.ficha === data.ficha) matches.push("la ficha");
      if (conflicting.docente === data.docente) matches.push("el docente");
      if (conflicting.ambiente === data.ambiente) matches.push("el ambiente");
      errors.push({
        field: "inicio",
        message: `Existe un cruce con ${matches.join(", ")} entre ${conflicting.inicio} y ${conflicting.fin}. Elige otro horario.`
      });
    }
  }
  return errors;
}

$("#sessionForm").addEventListener("submit", (event) => {
  event.preventDefault();
  clearErrors();
  $("#successMessage").hidden = true;
  const data = Object.fromEntries(fieldIds.map((field) => [field, $(`#${field}`).value]));
  const errors = validateSession(data);
  if (errors.length) {
    showErrors(errors);
    return;
  }

  sessions = sessions.map((item) => ({ ...item, reciente: false }));
  const newSession = { ...data, id: `sesion-${Date.now()}`, reciente: true };
  sessions.push(newSession);
  saveSessions();
  renderAll();

  const success = $("#successMessage");
  success.innerHTML = `
    <strong>Sesión registrada correctamente</strong>
    <span>Ficha ${newSession.ficha}, ${newSession.docente}, ${newSession.ambiente}, ${dateParts(newSession.fecha).full}, de ${newSession.inicio} a ${newSession.fin}.</span>
    <div class="success-actions"><button class="button secondary small-button" type="button" id="viewCreatedSession">Ver en calendario</button></div>`;
  success.hidden = false;
  success.focus();
  $("#viewCreatedSession").addEventListener("click", () => routeTo("calendario"));
});

$("#sessionForm").addEventListener("reset", () => {
  setTimeout(() => {
    clearErrors();
    $("#successMessage").hidden = true;
  }, 0);
});

fieldIds.forEach((id) => {
  $(`#${id}`).addEventListener("input", () => {
    $(`#${id}`).removeAttribute("aria-invalid");
    $(`#${id}Error`).textContent = "";
  });
});

function renderCalendar() {
  const days = [
    { date: "2026-10-19", label: "Lunes", number: "19" },
    { date: "2026-10-20", label: "Martes", number: "20" },
    { date: "2026-10-21", label: "Miércoles", number: "21" },
    { date: "2026-10-22", label: "Jueves", number: "22", today: true },
    { date: "2026-10-23", label: "Viernes", number: "23" }
  ];
  $("#calendarCount").textContent = `${sessions.length} ${sessions.length === 1 ? "sesión registrada" : "sesiones registradas"}`;
  const grid = $("#calendarGrid");
  grid.replaceChildren();

  days.forEach((day) => {
    const column = document.createElement("section");
    column.className = `calendar-day${day.today ? " today" : ""}`;
    column.setAttribute("aria-label", `${day.label} ${day.number} de octubre`);
    column.innerHTML = `<div class="day-header"><strong>${day.label}</strong><small>${day.number} OCT</small></div><div class="day-sessions"></div>`;
    const container = $(".day-sessions", column);
    sessions
      .filter((session) => session.fecha === day.date)
      .sort((a, b) => a.inicio.localeCompare(b.inicio))
      .forEach((session) => {
        const event = document.createElement("article");
        event.className = `calendar-event${session.reciente ? " new-event" : ""}`;
        event.innerHTML = `<strong>Ficha ${session.ficha}</strong><small>${session.docente}</small><small>${session.ambiente}</small><time>${session.inicio} - ${session.fin}</time>`;
        container.append(event);
      });
    grid.append(column);
  });
}

function toMinutes(time) {
  const [hours, minutes] = time.split(":").map(Number);
  return hours * 60 + minutes;
}

function sessionHours(session) {
  return (toMinutes(session.fin) - toMinutes(session.inicio)) / 60;
}

function renderLoad() {
  const teachers = ["Ana Torres", "Luis Pérez", "Carolina Ruiz"];
  const rows = teachers.map((teacher) => {
    const teacherSessions = sessions.filter((session) => session.docente === teacher);
    return {
      teacher,
      sessions: teacherSessions.length,
      hours: teacherSessions.reduce((sum, session) => sum + sessionHours(session), 0)
    };
  });
  const total = rows.reduce((sum, row) => sum + row.hours, 0);
  const average = total / teachers.length;
  const capacity = teachers.length * 20;
  const occupancy = Math.min(100, Math.round((total / capacity) * 100));
  const top = [...rows].sort((a, b) => b.hours - a.hours)[0];

  $("#topTeacher").textContent = top.teacher;
  $("#totalHours").textContent = `${formatNumber(total)} h`;
  $("#averageHours").textContent = `${formatNumber(average)} h`;
  $("#occupancy").textContent = `${occupancy} %`;
  $("#occupancyBar").style.width = `${occupancy}%`;

  const body = $("#loadTableBody");
  body.replaceChildren();
  rows.forEach((row) => {
    const rowOccupancy = Math.min(100, Math.round((row.hours / 20) * 100));
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${row.teacher}</strong></td>
      <td>${row.sessions}</td>
      <td>${formatNumber(row.hours)} horas</td>
      <td><div class="occupancy-cell"><div class="mini-track" aria-hidden="true"><span style="width:${rowOccupancy}%"></span></div><span>${rowOccupancy}%</span></div></td>`;
    body.append(tr);
  });
}

function formatNumber(value) {
  return value.toLocaleString("es-CO", { maximumFractionDigits: 1 });
}

$("#downloadSummary").addEventListener("click", () => {
  const header = "Docente,Sesiones,Horas\n";
  const teachers = ["Ana Torres", "Luis Pérez", "Carolina Ruiz"];
  const rows = teachers.map((teacher) => {
    const assigned = sessions.filter((session) => session.docente === teacher);
    const hours = assigned.reduce((sum, session) => sum + sessionHours(session), 0);
    return `${teacher},${assigned.length},${formatNumber(hours)}`;
  }).join("\n");
  const blob = new Blob([header + rows], { type: "text/csv;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "resumen-carga-horaria.csv";
  link.click();
  URL.revokeObjectURL(link.href);
  showToast("Resumen de carga horaria descargado.");
});

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(showToast.timeout);
  showToast.timeout = setTimeout(() => { toast.hidden = true; }, 3200);
}

function renderAll() {
  renderHome();
  renderCalendar();
  renderLoad();
}

window.addEventListener("hashchange", () => routeTo(location.hash.slice(1), false));
renderAll();
routeTo(location.hash.slice(1) || "inicio", false);
