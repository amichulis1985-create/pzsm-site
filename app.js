const config = window.PZSM_CONFIG || {};

const densitySettings = {
  D350: { classes: ["B2,0"], weights: [5.5, 8.2, 10.9, 13.7, 16.4, 21.9] },
  D400: { classes: ["B2,0"], weights: [6.3, 9.4, 12.5, 15.6, 18.8, 25.0] },
  D500: { classes: ["B2,5", "B3,5"], weights: [7.8, 11.7, 15.6, 19.5, 23.4, 31.3] },
  D600: { classes: ["B2,5", "B3,5"], weights: [9.4, 14.1, 18.8, 23.4, 28.1, 37.5] }
};
const widths = [100, 150, 200, 250, 300, 400];
const wholeBlocks = { 100: 64, 150: 42, 200: 32, 250: 25, 300: 21, 400: 16 };
const nomenclature = [];
Object.entries(densitySettings).forEach(([density, settings]) => {
  settings.classes.forEach(strength => {
    widths.forEach((width, index) => nomenclature.push({
      density, strength, length: 625, width, height: 250,
      purpose: width < 200 ? "Перегородки и внутренние стены" : "Наружные и внутренние стены",
      volume: 0.625 * (width / 1000) * 0.25,
      whole: wholeBlocks[width], weight: settings.weights[index]
    }));
  });
});

const body = document.querySelector("#nomenclature-body");
const count = document.querySelector("#table-count");
let activeFilter = "all";

function visibleRows() {
  return activeFilter === "all" ? nomenclature : nomenclature.filter(item => item.density === activeFilter);
}
function renderTable() {
  const rows = visibleRows();
  body.innerHTML = rows.map(item => `<tr>
    <td>${item.density}</td><td>${item.strength}</td>
    <td>${item.length} × ${item.width} × ${item.height}</td>
    <td>${item.purpose}</td><td>${item.volume.toFixed(4).replace(".", ",")}</td>
    <td>${item.whole}</td><td>${item.weight.toFixed(1).replace(".", ",")}</td>
  </tr>`).join("");
  count.textContent = `Показано позиций: ${rows.length} из ${nomenclature.length}`;
}

document.querySelectorAll("[data-filter]").forEach(button => button.addEventListener("click", () => {
  activeFilter = button.dataset.filter;
  document.querySelectorAll("[data-filter]").forEach(item => item.classList.toggle("active", item === button));
  renderTable();
}));
document.querySelectorAll("[data-density]").forEach(button => button.addEventListener("click", () => {
  const target = document.querySelector(`[data-filter="${button.dataset.density}"]`);
  target?.click();
  document.querySelector(".table-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
}));

const toast = document.querySelector("#toast");
let toastTimer;
function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
}

document.querySelector("#copy-sizes")?.addEventListener("click", async () => {
  const rows = visibleRows();
  const lines = ["Планируемые размеры блоков ПЗСМ", ...rows.map(i => `${i.density} ${i.strength}: ${i.length} × ${i.width} × ${i.height} мм`), "Номенклатура предварительная и может быть уточнена."];
  try { await navigator.clipboard.writeText(lines.join("\n")); showToast(`Скопировано позиций: ${rows.length}`); }
  catch { showToast("Не удалось скопировать. Выделите данные в таблице."); }
});

const menuButton = document.querySelector(".menu-toggle");
const nav = document.querySelector(".site-nav");
function closeMenu() { nav.classList.remove("open"); document.body.classList.remove("menu-open"); menuButton.setAttribute("aria-expanded", "false"); }
menuButton?.addEventListener("click", () => {
  const opened = nav.classList.toggle("open");
  document.body.classList.toggle("menu-open", opened);
  menuButton.setAttribute("aria-expanded", String(opened));
});
nav?.querySelectorAll("a").forEach(link => link.addEventListener("click", closeMenu));

document.querySelectorAll("[data-interest]").forEach(link => link.addEventListener("click", () => {
  const select = document.querySelector("select[name=interest]");
  if (select) select.value = link.dataset.interest;
}));

const form = document.querySelector("#lead-form");
const status = document.querySelector("#form-status");
form?.addEventListener("submit", async event => {
  event.preventDefault();
  form.querySelectorAll("label").forEach(label => label.classList.remove("invalid"));
  if (form.website.value) return;
  if (!form.checkValidity()) {
    [...form.elements].filter(el => !el.checkValidity()).forEach(el => el.closest("label")?.classList.add("invalid"));
    status.textContent = "Заполните обязательные поля и подтвердите согласие.";
    return;
  }
  if (!config.formEndpoint) {
    status.textContent = "Форма готова, но канал отправки ещё не подключён. Контактные данные не отправлены.";
    return;
  }
  const submit = form.querySelector("button[type=submit]");
  submit.disabled = true;
  status.textContent = "Отправляем заявку…";
  try {
    const response = await fetch(config.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(Object.fromEntries(new FormData(form))) });
    if (!response.ok) throw new Error("Request failed");
    form.reset();
    status.textContent = "Спасибо. Мы сохраним ваши контактные данные и свяжемся по мере подготовки коммерческих предложений и начала продаж продукции ПЗСМ.";
  } catch {
    status.textContent = "Не удалось отправить заявку. Попробуйте позднее или свяжитесь с нами по электронной почте.";
  } finally { submit.disabled = false; }
});

function applyContacts() {
  const address = document.querySelector("#production-address");
  const phone = document.querySelector("#contact-phone");
  const email = document.querySelector("#contact-email");
  const details = document.querySelector("#legal-details");
  if (config.productionAddress) address.textContent = config.productionAddress;
  if (config.contactPhone) phone.innerHTML = `<a href="tel:${config.contactPhone.replace(/[^+\d]/g, "")}">${config.contactPhone}</a>`;
  if (config.contactEmail) email.innerHTML = `<a href="mailto:${config.contactEmail}">${config.contactEmail}</a>`;
  if (config.legalDetails) details.textContent = config.legalDetails;
}

document.querySelector("#year").textContent = new Date().getFullYear();
renderTable();
applyContacts();
