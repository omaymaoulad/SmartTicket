frappe.ui.form.on("Ticket Settings", {
  refresh(frm) {
    frm.add_custom_button(__("Tester la connexion Ollama"), () => {
      frappe.call({ method: "smart_ticket.api.test_ollama",
        callback: (r) => frappe.msgprint(r.message.ok
          ? __("Connexion OK. Modèles : ") + r.message.models.join(", ")
          : __("Ollama est inaccessible")) });
    });
    if (frappe.user.has_role("Ticket Manager") || frappe.user.has_role("System Manager")) {
      frm.add_custom_button(__("Réindexer la base de connaissances"), () => {
        frappe.call({ method: "smart_ticket.api.reindex_now",
          callback: () => frappe.show_alert(__("Réindexation lancée en arrière-plan")) });
      });
    }
  },
});
