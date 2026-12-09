frappe.ui.form.on("Issue", {
  setup(frm) {
    // Rafraîchir automatiquement quand le worker a terminé l'analyse
    frappe.realtime.on("st_ai_done", (data) => {
      if (frm.doc && data.issue === frm.doc.name) frm.reload_doc();
    });
  },
 
  refresh(frm) {
    if (frm.is_new()) { st_setup_new_form(frm); return; }
 
    st_show_sla(frm);
    st_render_ai_panel(frm);
 
    if (["Pending", "Processing"].includes(frm.doc.st_ai_status)) {
      frm.dashboard.set_headline(__("Analyse IA en cours..."));
    }
    if (frappe.user.has_role("Ticket Agent") || frappe.user.has_role("Ticket Manager")) {
      frm.add_custom_button(__("Relancer l'analyse IA"), () => {
        frappe.call({ method: "smart_ticket.api.reanalyze_ticket",
          args: { issue: frm.doc.name },
          callback: () => { frappe.show_alert(__("Analyse relancée")); frm.reload_doc(); } });
      }, __("Smart Ticket"));
    }
  },
 
  st_impact(frm) { st_preview_priority(frm); },
  st_urgency(frm) { st_preview_priority(frm); },
});
 
function st_setup_new_form(frm) {
  // Le demandeur ne choisit pas la priorité : elle est calculée
  const is_agent = frappe.user.has_role("Ticket Agent") || frappe.user.has_role("Support Team");
  frm.set_df_property("priority", "read_only", is_agent ? 0 : 1);
  st_preview_priority(frm);
}
 
function st_preview_priority(frm) {
  frappe.call({
    method: "smart_ticket.api.preview_priority",
    args: { subject: frm.doc.subject, description: frm.doc.description,
            impact: frm.doc.st_impact, urgency: frm.doc.st_urgency },
    callback: (r) => {
      if (!r.message) return;
      frm.set_value("priority", r.message.priority);
      frm.set_value("st_priority_reason", r.message.reason);
    },
  });
}
 
function st_show_sla(frm) {
  if (!frm.doc.resolution_by || ["Resolved", "Closed"].includes(frm.doc.status)) return;
  const minutes = moment(frm.doc.resolution_by).diff(moment(), "minutes");
  const label = minutes >= 0
    ? __("SLA : expire dans {0} h {1} min", [Math.floor(minutes / 60), minutes % 60])
    : __("SLA dépassé de {0} min", [Math.abs(minutes)]);
  frm.dashboard.add_indicator(label, minutes >= 0 ? "orange" : "red");
}
 
function st_render_ai_panel(frm) {
  const field = frm.fields_dict.st_ai_panel;
  if (!field) return;
  const esc = frappe.utils.escape_html;
  const d = frm.doc;
  if (!d.st_ai_status) { field.$wrapper.html(""); return; }
 
  let html = '<div class="st-ai-panel"><div class="st-ai-head"><b>' + __("Suggestion de l'IA") +
    "</b>";
  if (d.st_retrieval_score) {
    html += ' <span class="st-badge st-b-green">' + __("Pertinence des sources") + " : " +
      Math.round(d.st_retrieval_score) + " %</span>";
  }
  html += "</div>";
  if (d.st_predicted_category) {
    html += "<p>" + __("Catégorie proposée") + " : <b>" + esc(d.st_predicted_category) +
      "</b> (" + esc(d.st_ai_source || "") + ")</p>";
  }
  if (d.st_ai_explanation) html += "<p>" + esc(d.st_ai_explanation) + "</p>";
  if (d.st_suggested_solution) {
    html += "<p>" + __("Voici une solution suggérée :") + "</p><div>" +
      esc(d.st_suggested_solution).replace(/\n/g, "<br>") + "</div>";
  }
  let similar = [];
  try { similar = JSON.parse(d.st_similar_json || "[]"); } catch (e) { similar = []; }
  if (similar.length) {
    html += "<h6>" + __("Tickets similaires") + "</h6><ul>";
    similar.forEach((s) => {
      html += '<li><a href="/app/issue/' + encodeURIComponent(s.id) + '">' + esc(s.id) +
        "</a> \u2014 " + esc(s.title || "") + "</li>";
    });
    html += "</ul>";
  }
  html += "</div>";
  field.$wrapper.html(html);
}
