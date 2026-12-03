const menuButton = document.querySelector("#menuButton");

if (menuButton) {
  menuButton.addEventListener("click", () => {
    const open = document.body.classList.toggle("menu-open");
    menuButton.setAttribute("aria-expanded", String(open));
  });
}

const startInput = document.querySelector("#id_start_time");
const endInput = document.querySelector("#id_end_time");
const durationPreview = document.querySelector("#durationPreview");

function updateDuration() {
  if (!startInput || !endInput || !durationPreview || !startInput.value || !endInput.value) return;
  const [startHour, startMinute] = startInput.value.split(":").map(Number);
  const [endHour, endMinute] = endInput.value.split(":").map(Number);
  const minutes = endHour * 60 + endMinute - startHour * 60 - startMinute;
  durationPreview.innerHTML = minutes > 0
    ? `<strong>Duración:</strong> ${(minutes / 60).toLocaleString("es-CO", { maximumFractionDigits: 1 })} horas.`
    : "<strong>Duración:</strong> la hora final debe ser posterior.";
}

startInput?.addEventListener("input", updateDuration);
endInput?.addEventListener("input", updateDuration);
updateDuration();
