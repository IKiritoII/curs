"use strict";

const state = {
  events: [],
  selectedEventId: 1,
  preselectedTicketId: null,
};

const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
const panels = {
  "tab-poster": document.getElementById("panel-poster"),
  "tab-map": document.getElementById("panel-map"),
  "tab-order": document.getElementById("panel-order"),
  "tab-control": document.getElementById("panel-control"),
};

function activateTab(tabId, moveFocus = false) {
  for (const tab of tabs) {
    const isSelected = tab.id === tabId;
    tab.setAttribute("aria-selected", String(isSelected));
    tab.tabIndex = isSelected ? 0 : -1;
    const panel = panels[tab.id];
    if (panel) {
      panel.hidden = !isSelected;
      if (isSelected) {
        panel.setAttribute("tabindex", "0");
      } else {
        panel.removeAttribute("tabindex");
      }
    }
  }
  if (moveFocus) {
    document.getElementById(tabId)?.focus();
  }
}

for (const tab of tabs) {
  tab.addEventListener("click", () => activateTab(tab.id));
  tab.addEventListener("keydown", (event) => {
    const index = tabs.indexOf(tab);
    let nextIndex = null;
    if (event.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
    else if (event.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
    else if (event.key === "Home") nextIndex = 0;
    else if (event.key === "End") nextIndex = tabs.length - 1;
    if (nextIndex !== null) {
      event.preventDefault();
      activateTab(tabs[nextIndex].id, true);
    }
  });
}

async function apiGet(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Помилка завантаження даних");
  return data;
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Помилка виконання запиту");
  return data;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function statusBadge(text, kind) {
  const map = {
    free: "badge badge-free",
    reserved: "badge badge-reserved",
    sold: "badge badge-sold",
    redeemed: "badge badge-redeemed",
  };
  return el("span", map[kind] || "badge", text);
}

function ticketStatusKind(status) {
  if (status === "доступний") return "free";
  if (status === "заброньований") return "reserved";
  if (status === "проданий") return "sold";
  return "redeemed";
}

function orderStatusKind(status) {
  if (status === "оплачено") return "free";
  if (status === "очікує") return "reserved";
  return "sold";
}

function formatMoney(value) {
  return `${Number(value || 0).toFixed(2)} грн`;
}

function formatDateTime(dt) {
  return dt ? dt.slice(0, 16).replace("T", " ") : "—";
}

/* --- 1. АФІША ЗАХОДІВ --- */
async function loadFilters() {
  const data = await apiGet("/api/filters");
  state.events = data.events;

  const citySelect = document.getElementById("filter-city");
  for (const city of data.cities) {
    citySelect.appendChild(el("option", "", city)).value = city;
  }

  const genreSelect = document.getElementById("filter-genre");
  for (const genre of data.genres) {
    genreSelect.appendChild(el("option", "", genre)).value = genre;
  }

  const mapEventSelect = document.getElementById("map-event-select");
  const orderEventSelect = document.getElementById("order-event-select");
  for (const ev of data.events) {
    const label = `${ev.event_name} (${ev.start_datetime.slice(0, 10)}, ${ev.venue_name})`;
    const opt1 = el("option", "", label);
    opt1.value = String(ev.event_id);
    mapEventSelect.appendChild(opt1);

    const opt2 = el("option", "", label);
    opt2.value = String(ev.event_id);
    orderEventSelect.appendChild(opt2);
  }
}

async function loadPoster() {
  const form = document.getElementById("poster-filter-form");
  const params = new URLSearchParams();
  if (form.date_from.value) params.set("date_from", form.date_from.value);
  if (form.date_to.value) params.set("date_to", form.date_to.value);
  if (form.city.value) params.set("city", form.city.value);
  if (form.genre.value) params.set("genre", form.genre.value);

  const items = await apiGet(`/api/poster?${params.toString()}`);
  const tbody = document.getElementById("poster-tbody");
  tbody.replaceChildren();

  document.getElementById("poster-status").textContent = `Знайдено подій: ${items.length}`;

  if (items.length === 0) {
    const tr = el("tr");
    const td = el("td", "", "За обраними фільтрами подій не знайдено.");
    td.colSpan = 9;
    tr.appendChild(td);
    tbody.appendChild(tr);
    return;
  }

  for (const ev of items) {
    const tr = el("tr");

    const tdName = el("td");
    tdName.appendChild(el("strong", "", ev.event_name));
    tdName.appendChild(el("div", "", `Вік: ${ev.age_limit}+`));
    tr.appendChild(tdName);

    tr.appendChild(el("td", "", `${ev.event_type} / ${ev.genre}`));
    tr.appendChild(el("td", "", `${formatDateTime(ev.start_datetime)} (${ev.duration_min} хв)`));
    tr.appendChild(el("td", "", `${ev.venue_name} — ${ev.address}`));
    tr.appendChild(
      el("td", "", ev.wave_name ? `${ev.wave_name}: ${formatMoney(ev.base_price)}` : "Не вказано")
    );
    tr.appendChild(
      el("td", "", `Вільно: ${ev.free_count} | Бронь: ${ev.reserved_count} | Продано: ${ev.sold_count}`)
    );
    tr.appendChild(
      el("td", "", `${Number(ev.occupancy_pct || 0).toFixed(2)}% / ${formatMoney(ev.total_revenue)}`)
    );

    const tdStatus = el("td");
    tdStatus.appendChild(
      ev.is_sold_out
        ? statusBadge("Sold Out", "sold")
        : statusBadge(`Є квитки (${ev.free_count})`, "free")
    );
    tr.appendChild(tdStatus);

    const tdAction = el("td");
    const btn = el("button", "btn btn-small", "Схема залу");
    btn.type = "button";
    btn.addEventListener("click", async () => {
      state.selectedEventId = ev.event_id;
      document.getElementById("map-event-select").value = String(ev.event_id);
      await loadVenueMap(ev.event_id);
      activateTab("tab-map", true);
    });
    tdAction.appendChild(btn);
    tr.appendChild(tdAction);

    tbody.appendChild(tr);
  }
}

/* --- 2. СХЕМА МАЙДАНЧИКА ТА СЕКТОРИ --- */
async function loadVenueMap(eventId) {
  state.selectedEventId = Number(eventId);
  const data = await apiGet(`/api/venue-map?event_id=${state.selectedEventId}`);
  const ev = data.event;

  const summary = document.getElementById("map-event-summary");
  summary.replaceChildren();
  summary.appendChild(el("span", "", `Локація: ${ev.venue_name} (місткість: ${ev.total_capacity})`));
  summary.appendChild(el("span", "", `Дата: ${formatDateTime(ev.start_datetime)}`));
  summary.appendChild(
    el("span", "", `Хвиля: ${ev.wave_name || "—"} (${formatMoney(ev.base_price)})`)
  );
  summary.appendChild(el("span", "", `Заповненість: ${Number(ev.occupancy_pct || 0).toFixed(2)}%`));
  summary.appendChild(el("span", "", `Виторг: ${formatMoney(ev.total_revenue)}`));
  summary.appendChild(
    ev.is_sold_out ? statusBadge("Подія Sold Out", "sold") : statusBadge(`Вільно квитків: ${ev.free_count}`, "free")
  );

  const sectorsTbody = document.getElementById("sectors-tbody");
  sectorsTbody.replaceChildren();
  for (const s of data.sectors) {
    const tr = el("tr");
    tr.appendChild(el("td", "", s.sector_name));
    tr.appendChild(el("td", "", s.fixed_seats === "так" ? "так" : "ні"));
    tr.appendChild(el("td", "", `× ${Number(s.sector_coefficient).toFixed(2)}`));
    tr.appendChild(el("td", "", formatMoney(s.current_price)));
    tr.appendChild(el("td", "", s.free_count));
    tr.appendChild(el("td", "", s.reserved_count));
    tr.appendChild(el("td", "", `${s.sold_count} / ${s.redeemed_count}`));
    const tdAvail = el("td");
    tdAvail.appendChild(
      s.is_sold_out ? statusBadge("Sold Out", "sold") : statusBadge("Доступно", "free")
    );
    tr.appendChild(tdAvail);
    sectorsTbody.appendChild(tr);
  }

  const mapContainer = document.getElementById("seat-map-container");
  mapContainer.replaceChildren();

  for (const sector of data.sectors) {
    const block = el("div", "sector-block");
    const header = el("div", "sector-header");
    header.appendChild(
      el("span", "", `${sector.sector_name} — ${formatMoney(sector.current_price)}`)
    );
    header.appendChild(
      sector.is_sold_out
        ? statusBadge("Sold Out", "sold")
        : statusBadge(`Вільно: ${sector.free_count}`, "free")
    );
    block.appendChild(header);

    const sectorTickets = data.tickets.filter((t) => t.sector_id === sector.sector_id);
    if (sectorTickets.length === 0) {
      block.appendChild(el("p", "status-line", "Квитки в цьому секторі ще не сформовані."));
      mapContainer.appendChild(block);
      continue;
    }

    const grid = el("div", "seat-grid");
    for (const t of sectorTickets) {
      const kind = ticketStatusKind(t.status);
      const seatLabel =
        t.row_no && t.seat_no ? `Ряд ${t.row_no}, Місце ${t.seat_no}` : `Вхідний (№${t.tickets_id})`;
      const btn = el("button", `seat-btn seat-${kind}`);
      btn.type = "button";
      btn.appendChild(el("div", "", seatLabel));
      btn.appendChild(el("small", "", `№${t.tickets_id} · ${t.status}`));

      if (t.status === "доступний") {
        btn.title = "Натисніть, щоб перейти до оформлення цього квитка";
        btn.addEventListener("click", async () => {
          state.preselectedTicketId = t.tickets_id;
          document.getElementById("order-event-select").value = String(ev.event_id);
          await loadOrderTickets(ev.event_id);
          activateTab("tab-order", true);
        });
      } else {
        btn.disabled = true;
      }
      grid.appendChild(btn);
    }

    block.appendChild(grid);
    mapContainer.appendChild(block);
  }
}

/* --- 3. ОФОРМЛЕННЯ ЗАМОВЛЕННЯ ТА ВИКУПУ --- */
async function loadCustomers() {
  const customers = await apiGet("/api/customers");
  const select = document.getElementById("order-customer-select");
  const current = select.value;
  select.replaceChildren();
  for (const c of customers) {
    const opt = el("option", "", `${c.full_name} (${c.phone})`);
    opt.value = String(c.customer_id);
    select.appendChild(opt);
  }
  if (current) select.value = current;
}

function updateOrderTotal() {
  const checked = Array.from(document.querySelectorAll('input[name="ticket_ids"]:checked'));
  const sum = checked.reduce((acc, input) => acc + Number(input.dataset.price || 0), 0);
  document.getElementById("order-total-line").textContent =
    `Обрано квитків: ${checked.length} · Сума: ${formatMoney(sum)}`;
}

async function loadOrderTickets(eventId) {
  const data = await apiGet(`/api/venue-map?event_id=${Number(eventId)}`);
  const container = document.getElementById("order-tickets-list");
  container.replaceChildren();

  const available = data.tickets.filter((t) => t.status === "доступний");
  if (available.length === 0) {
    container.appendChild(el("p", "status-line", "На цю подію вільних квитків немає (Sold Out)."));
    updateOrderTotal();
    return;
  }

  for (const t of available) {
    const row = el("div", "ticket-check-item");
    const checkbox = el("input");
    checkbox.type = "checkbox";
    checkbox.name = "ticket_ids";
    checkbox.id = `order-tkt-${t.tickets_id}`;
    checkbox.value = String(t.tickets_id);
    checkbox.dataset.price = String(t.price);
    if (state.preselectedTicketId === t.tickets_id) {
      checkbox.checked = true;
      state.preselectedTicketId = null;
    }
    checkbox.addEventListener("change", updateOrderTotal);

    const place = t.row_no && t.seat_no ? `Ряд ${t.row_no}, Місце ${t.seat_no}` : "без фіксованого місця";
    const label = el(
      "label",
      "",
      `№${t.tickets_id} — ${t.sector_name} (${place}) — ${formatMoney(t.price)}`
    );
    label.htmlFor = checkbox.id;

    row.appendChild(checkbox);
    row.appendChild(label);
    container.appendChild(row);
  }
  updateOrderTotal();
}

async function loadOrders() {
  const orders = await apiGet("/api/orders");
  const tbody = document.getElementById("orders-tbody");
  tbody.replaceChildren();

  for (const ord of orders) {
    const tr = el("tr");
    const tdNum = el("td");
    tdNum.appendChild(el("strong", "", `Замовлення №${ord.order_id}`));
    tdNum.appendChild(el("div", "", formatDateTime(ord.created_at)));
    tr.appendChild(tdNum);

    tr.appendChild(el("td", "", `${ord.full_name} (${ord.phone})`));
    tr.appendChild(
      el(
        "td",
        "",
        ord.ticket_count > 0
          ? `${(ord.event_name || "").replaceAll(",", ", ")} (${ord.ticket_count} шт.: ${ord.ticket_numbers || ""})`
          : "Квитки повернено в продаж"
      )
    );
    tr.appendChild(el("td", "", formatMoney(ord.total_amount)));

    const tdStatus = el("td");
    tdStatus.appendChild(statusBadge(ord.payment_status, orderStatusKind(ord.payment_status)));
    tr.appendChild(tdStatus);

    const tdAct = el("td");
    if (ord.payment_status === "очікує") {
      const group = el("div", "action-group");
      const payBtn = el("button", "btn btn-small btn-primary", "Викупити");
      payBtn.type = "button";
      payBtn.addEventListener("click", () => handleOrderAction(ord.order_id, "оплачено"));

      const cancelBtn = el("button", "btn btn-small btn-danger", "Анулювати");
      cancelBtn.type = "button";
      cancelBtn.addEventListener("click", () => handleOrderAction(ord.order_id, "анульовано"));

      group.appendChild(payBtn);
      group.appendChild(cancelBtn);
      tdAct.appendChild(group);
    } else {
      tdAct.textContent = "—";
    }
    tr.appendChild(tdAct);

    tbody.appendChild(tr);
  }
}

async function handleOrderAction(orderId, newStatus) {
  const msgBox = document.getElementById("orders-action-message");
  msgBox.className = "message-box";
  try {
    const res = await apiPost("/api/orders/status", {
      order_id: orderId,
      payment_status: newStatus,
    });
    msgBox.className = "message-box message-ok";
    msgBox.textContent = `Замовлення №${res.order_id} переведено у статус «${res.payment_status}».`;
    await refreshAllViews();
  } catch (err) {
    msgBox.className = "message-box message-err";
    msgBox.textContent = err.message;
  }
}

/* --- 4. МОДУЛЬ КОНТРОЛЕРА --- */
async function loadSampleBarcodes() {
  const items = await apiGet("/api/barcodes");
  const tbody = document.getElementById("sample-barcodes-tbody");
  tbody.replaceChildren();

  for (const item of items) {
    const tr = el("tr");
    tr.appendChild(el("td", "", item.barcode));
    tr.appendChild(el("td", "", `№${item.tickets_id}`));
    tr.appendChild(el("td", "", item.event_name));
    tr.appendChild(el("td", "", item.sector_name));

    const tdStatus = el("td");
    tdStatus.appendChild(statusBadge(item.status, ticketStatusKind(item.status)));
    tr.appendChild(tdStatus);

    tr.appendChild(el("td", "", item.checked_in_at || "—"));

    const tdBtn = el("td");
    const btn = el("button", "btn btn-small", "Підставити");
    btn.type = "button";
    btn.addEventListener("click", () => {
      const input = document.getElementById("barcode-input");
      input.value = item.barcode;
      input.focus();
    });
    tdBtn.appendChild(btn);
    tr.appendChild(tdBtn);

    tbody.appendChild(tr);
  }
}

async function runCheckin(redeem) {
  const input = document.getElementById("barcode-input");
  const resultBox = document.getElementById("checkin-result");
  const redeemBtn = document.getElementById("checkin-redeem-btn");
  const checkOnlyBtn = document.getElementById("checkin-only-btn");

  const barcode = input.value.trim();
  if (!barcode) {
    input.focus();
    return;
  }

  redeemBtn.disabled = true;
  checkOnlyBtn.disabled = true;
  resultBox.replaceChildren();

  try {
    const res = await apiPost("/api/checkin", { barcode, redeem });
    const card = el("div", "checkin-card");
    if (res.valid) {
      card.classList.add("message-ok");
    } else if (res.outcome === "already_redeemed") {
      card.classList.add("message-warn");
    } else {
      card.classList.add("message-err");
    }

    card.appendChild(el("strong", "", res.message));

    if (res.ticket) {
      const t = res.ticket;
      const dl = el("dl");
      const rows = [
        ["Штрихкод / номер", `${t.barcode} / №${t.tickets_id}`],
        ["Подія", `${t.event_name} (${formatDateTime(t.start_datetime)})`],
        ["Локація / Сектор", `${t.venue_name} / ${t.sector_name}`],
        ["Місце", t.row_no && t.seat_no ? `Ряд ${t.row_no}, Місце ${t.seat_no}` : "Без фіксованого місця"],
        ["Покупець / Замовлення", t.customer_name ? `${t.customer_name} (Замовлення №${t.order_id})` : "Не прив'язано"],
        ["Поточний статус", t.status],
        ["Час проходу", t.checked_in_at || "—"],
      ];
      for (const [k, v] of rows) {
        dl.appendChild(el("dt", "", k));
        dl.appendChild(el("dd", "", v));
      }
      card.appendChild(dl);
    }

    resultBox.appendChild(card);
    if (redeem && res.valid) {
      await refreshAllViews();
    }
  } catch (err) {
    const errDiv = el("div", "message-err", err.message);
    resultBox.appendChild(errDiv);
  } finally {
    redeemBtn.disabled = false;
    checkOnlyBtn.disabled = false;
  }
}

async function refreshAllViews() {
  const orderEventId = document.getElementById("order-event-select").value || state.selectedEventId;
  await Promise.all([
    loadPoster(),
    loadVenueMap(state.selectedEventId),
    loadCustomers(),
    loadOrderTickets(orderEventId),
    loadOrders(),
    loadSampleBarcodes(),
  ]);
}

function wireEvents() {
  const filterForm = document.getElementById("poster-filter-form");
  filterForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    await loadPoster();
  });

  document.getElementById("filter-reset-btn").addEventListener("click", async () => {
    filterForm.reset();
    await loadPoster();
  });

  document.getElementById("map-event-select").addEventListener("change", async (e) => {
    await loadVenueMap(e.target.value);
  });

  document.getElementById("order-event-select").addEventListener("change", async (e) => {
    await loadOrderTickets(e.target.value);
  });

  for (const radio of document.querySelectorAll('input[name="customer_mode"]')) {
    radio.addEventListener("change", (e) => {
      const isNew = e.target.value === "new";
      document.getElementById("existing-customer-box").hidden = isNew;
      document.getElementById("new-customer-box").hidden = !isNew;
      document.getElementById("new-cust-name").required = isNew;
      document.getElementById("new-cust-email").required = isNew;
      document.getElementById("new-cust-phone").required = isNew;
    });
  }

  const orderForm = document.getElementById("order-form");
  orderForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const submitBtn = document.getElementById("order-submit-btn");
    const msgBox = document.getElementById("order-message");
    msgBox.className = "message-box";
    msgBox.textContent = "";

    const ticketIds = Array.from(
      document.querySelectorAll('input[name="ticket_ids"]:checked')
    ).map((cb) => Number(cb.value));

    const mode = orderForm.customer_mode.value;
    const payload = {
      ticket_ids: ticketIds,
      payment_status: orderForm.payment_status.value,
    };

    if (mode === "new") {
      payload.new_customer = {
        full_name: document.getElementById("new-cust-name").value,
        email: document.getElementById("new-cust-email").value,
        phone: document.getElementById("new-cust-phone").value,
      };
    } else {
      payload.customer_id = Number(document.getElementById("order-customer-select").value);
    }

    submitBtn.disabled = true;
    try {
      const res = await apiPost("/api/orders", payload);
      msgBox.className = "message-box message-ok";
      msgBox.textContent = `Створено замовлення №${res.order_id} (${res.payment_status}). Статус квитків: «${res.ticket_status}».`;
      document.getElementById("new-cust-name").value = "";
      document.getElementById("new-cust-email").value = "";
      document.getElementById("new-cust-phone").value = "";
      await refreshAllViews();
    } catch (err) {
      msgBox.className = "message-box message-err";
      msgBox.textContent = err.message;
    } finally {
      submitBtn.disabled = false;
    }
  });

  document.getElementById("checkin-form").addEventListener("submit", (e) => {
    e.preventDefault();
    runCheckin(true);
  });

  document.getElementById("checkin-only-btn").addEventListener("click", () => {
    runCheckin(false);
  });
}

async function init() {
  wireEvents();
  await loadFilters();
  await refreshAllViews();
  const [tabName, code] = decodeURIComponent(location.hash.slice(1)).split("=");
  if (panels[`tab-${tabName}`]) activateTab(`tab-${tabName}`);
  if (tabName === "map" && code) {
    document.getElementById("map-event-select").value = code;
    await loadVenueMap(code);
  }
  if (tabName === "order" && code) {
    document.getElementById("order-event-select").value = code;
    await loadOrderTickets(code);
  }
  if (tabName === "control" && code) {
    document.getElementById("barcode-input").value = code;
    await runCheckin(false);
  }
}

init().catch((err) => {
  document.getElementById("poster-status").textContent = `Помилка ініціалізації: ${err.message}`;
});
