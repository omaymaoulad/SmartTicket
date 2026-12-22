frappe.dom.set_style(`
.st-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 16px 0 18px; }
.st-kpi { border-radius: 12px; padding: 16px 18px; }
.st-kpi-value { font-size: 28px; font-weight: 700; line-height: 1.1; }
.st-kpi-label { font-size: 13px; opacity: .75; margin-top: 4px; }
.st-k-blue { background: #eff6ff; color: #1d4ed8; }
.st-k-green { background: #ecfdf3; color: #067647; }
.st-k-red { background: #fef3f2; color: #b42318; }
.st-k-purple { background: #f4f3ff; color: #5925dc; }

.st-table-wrap { overflow-x: auto; background: var(--card-bg); border-radius: 12px;
                 border: 1px solid var(--border-color); }
.st-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.st-table th { text-align: left; padding: 10px 12px; color: var(--text-muted); font-weight: 600; }
.st-table td { padding: 10px 12px; border-top: 1px solid var(--border-color); }
.st-table tbody tr { cursor: pointer; }
.st-table tbody tr:hover { background: var(--fg-hover-color); }

.st-badge { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; }
.st-b-blue { background: #dbeafe; color: #1d4ed8; }
.st-b-green { background: #dcfce7; color: #067647; }
.st-b-red { background: #fee2e2; color: #b42318; }
.st-b-orange { background: #ffedd5; color: #c4320a; }
.st-b-gray { background: #f2f4f7; color: #475467; }
.st-pager { display: flex; gap: 8px; align-items: center; justify-content: flex-end; padding: 10px 0; }

@media (max-width: 768px) { .st-kpis { grid-template-columns: repeat(2, 1fr); } }
`, "st-dashboard-style");
frappe.pages["smart-ticket-dashboard"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper, title: __("Tickets"), single_column: true,
  });
  page.set_primary_action(__("Nouveau Ticket"), () => frappe.new_doc("Issue"), "add");
  wrapper.st_dashboard = new SmartTicketDashboard(page);
};
 
frappe.pages["smart-ticket-dashboard"].on_page_show = function (wrapper) {
  const dash = wrapper.st_dashboard;
  if (!dash) return;
  dash.mine = !!(frappe.route_options && frappe.route_options.mine);
  dash.start = 0;
  dash.refresh();
};
 
const ST_STATUS = {
  Open: ["Ouvert", "st-b-blue"], Replied: ["En cours", "st-b-orange"],
  "On Hold": ["En attente", "st-b-gray"], Resolved: ["Résolu", "st-b-green"],
  Closed: ["Fermé", "st-b-gray"],
};
const ST_PRIORITY = {
  Critique: "st-b-red", Haute: "st-b-red", Moyenne: "st-b-orange", Basse: "st-b-green",
};
 
class SmartTicketDashboard {
  constructor(page) {
    this.page = page;
    this.mine = false;
    this.start = 0;
    this.page_length = 10;
    this.$body = $('<div class="st-dash"></div>').appendTo(page.main);
    this.make_filters();
    this.refresh();
  }
 
  make_filters() {
    const me = this;
    const change = () => { me.start = 0; me.refresh(); };
    const $bar = $('<div class="st-filters" style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px"></div>')
      .insertBefore(this.$body);
    const css = 'style="max-width:220px"';
    const $search = $('<input type="text" class="form-control" ' + css +
      ' placeholder="' + __("Rechercher un ticket...") + '">').appendTo($bar);
    const $status = $('<select class="form-control" ' + css + "></select>").appendTo($bar);
    const $type = $('<select class="form-control" ' + css + "></select>").appendTo($bar);
    const $agent = $('<select class="form-control" ' + css + "></select>").appendTo($bar);

    const fill = ($sel, rows) => rows.forEach(([v, label]) =>
      $("<option></option>").val(v).text(label).appendTo($sel));
    fill($status, [["", __("Tous les statuts")], ["Open", __("Ouvert")],
      ["Replied", __("En cours")], ["On Hold", __("En attente")],
      ["Resolved", __("Résolu")], ["Closed", __("Fermé")]]);
    fill($type, [["", __("Toutes les catégories")]]);
    fill($agent, [["", __("Tous les agents")]]);

    frappe.db.get_list("Issue Type", { fields: ["name"], limit: 50 })
      .then((rows) => fill($type, rows.map((r) => [r.name, r.name]))).catch(() => {});
    frappe.db.get_list("Support Agent", { fields: ["user", "full_name"], limit: 50 })
      .then((rows) => fill($agent, rows.map((r) => [r.user, r.full_name || r.user]))).catch(() => {});

    let timer = null;
    $search.on("input", () => { clearTimeout(timer); timer = setTimeout(change, 350); });
    $status.on("change", change);
    $type.on("change", change);
    $agent.on("change", change);

    // Même interface que l'ancien code : refresh() n'a pas besoin d'être modifié
    this.f_search = { get_value: () => $search.val() };
    this.f_status = { get_value: () => $status.val() };
    this.f_type = { get_value: () => $type.val() };
    this.f_agent = { get_value: () => $agent.val() };
  }
 
  refresh() {
    frappe.call({
      method: "smart_ticket.api.get_dashboard_data",
      args: {
        search: this.f_search.get_value(), status: this.f_status.get_value(),
        issue_type: this.f_type.get_value(), agent: this.f_agent.get_value(),
        mine: this.mine ? 1 : 0, start: this.start, page_length: this.page_length,
      },
      callback: (r) => this.render(r.message),
    });
  }
 
  card(label, value, cls) {
    return '<div class="st-kpi ' + cls + '"><div class="st-kpi-value">' + value +
      '</div><div class="st-kpi-label">' + label + "</div></div>";
  }
 
  render(data) {
    const esc = frappe.utils.escape_html;
    const k = data.kpis;
    let html = '<div class="st-kpis">' +
      this.card(__("Total"), k.total, "st-k-blue") +
      this.card(__("Résolus"), k.resolved, "st-k-green") +
      this.card(__("Urgents"), k.urgent, "st-k-red") +
      this.card(__("Dépassés SLA"), k.sla_failed, "st-k-purple") + "</div>";
 
    html += '<div class="st-table-wrap"><table class="st-table"><thead><tr>' +
      "<th>#</th><th>Sujet</th><th>Catégorie</th><th>Priorité</th><th>Statut</th>" +
      "<th>Assigné à</th><th>Date création</th></tr></thead><tbody>";
    data.rows.forEach((r) => {
      const st = ST_STATUS[r.status] || [r.status, "st-b-gray"];
      html += '<tr data-name="' + esc(r.name) + '"><td>' + esc(r.name) + "</td><td>" +
        esc(r.subject || "") + '</td><td><span class="st-badge st-b-blue">' +
        esc(r.issue_type || "-") + '</span></td><td><span class="st-badge ' +
        (ST_PRIORITY[r.priority] || "st-b-gray") + '">' + esc(r.priority || "-") +
        '</span></td><td><span class="st-badge ' + st[1] + '">' + st[0] + "</span></td><td>" +
        esc(r.assigned_to || "-") + "</td><td>" +
        frappe.datetime.str_to_user(r.creation) + "</td></tr>";
    });
    html += "</tbody></table></div>";
 
    const end = Math.min(data.start + data.page_length, data.total_rows);
    html += '<div class="st-pager"><span>' + (data.total_rows ? data.start + 1 : 0) + "-" + end +
      " / " + data.total_rows + '</span><button class="btn btn-xs btn-default st-prev">&lt;</button>' +
      '<button class="btn btn-xs btn-default st-next">&gt;</button></div>';
 
    this.$body.html(html);
    this.$body.find("tbody tr").on("click", (e) =>
      frappe.set_route("Form", "Issue", $(e.currentTarget).data("name")));
    this.$body.find(".st-prev").on("click", () => {
      this.start = Math.max(0, this.start - this.page_length); this.refresh(); });
    this.$body.find(".st-next").on("click", () => {
      if (end < data.total_rows) { this.start += this.page_length; this.refresh(); } });
  }
}
