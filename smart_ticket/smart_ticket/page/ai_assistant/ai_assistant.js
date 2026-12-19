frappe.dom.set_style(`
.st-chat-wrap { display: grid; grid-template-columns: 260px 1fr; gap: 16px; margin-top: 12px; }
.st-chat-side { background: var(--card-bg); border: 1px solid var(--border-color);
                border-radius: 12px; padding: 14px; align-self: start; }
.st-quick { display: block; width: 100%; text-align: left; margin-bottom: 8px; white-space: normal; }
.st-chat-main { background: var(--card-bg); border: 1px solid var(--border-color);
                border-radius: 12px; display: flex; flex-direction: column; height: 65vh; }
.st-chat-msgs { flex: 1; overflow-y: auto; padding: 16px; }
.st-msg { max-width: 80%; padding: 10px 14px; border-radius: 12px; margin-bottom: 12px;
          line-height: 1.5; width: fit-content; }
.st-msg-user { background: #dbeafe; color: #1d4ed8; margin-left: auto; }
.st-msg-bot { background: var(--control-bg); }
.st-src { display: inline-block; margin: 6px 6px 0 0; padding: 2px 10px; border-radius: 999px;
          background: #f2f4f7; font-size: 12px; color: #475467; }
.st-chat-input { display: flex; gap: 8px; padding: 12px; border-top: 1px solid var(--border-color); }
.st-chat-input input { flex: 1; }
@media (max-width: 768px) { .st-chat-wrap { grid-template-columns: 1fr; } }
`, "st-assistant-style");
 
frappe.pages["ai-assistant"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper, title: __("Assistant IA"), single_column: true,
  });
  wrapper.st_assistant = new SmartTicketAssistant(page);
};
 
const ST_QUICK = [
  "Comment réinitialiser mon mot de passe ?",
  "Pourquoi mon VPN ne fonctionne pas ?",
  "Comment créer un ticket ?",
  "Voir mes tickets ouverts",
];
 
class SmartTicketAssistant {
  constructor(page) {
    this.page = page;
    this.cid = null;
    this.busy = false;
    this.last_question = "";
    this.make();
    this.add_bot(__("Bonjour ! Posez-moi votre question informatique."), [], false);
  }
 
  make() {
    const esc = frappe.utils.escape_html;
    const quick = ST_QUICK.map((q) =>
      '<button class="btn btn-default btn-sm st-quick">' + esc(q) + "</button>").join("");
    this.$root = $(
      '<div class="st-chat-wrap">' +
        '<div class="st-chat-side"><h6>' + __("Suggestions rapides") + "</h6>" + quick + "</div>" +
        '<div class="st-chat-main"><div class="st-chat-msgs"></div>' +
          '<div class="st-chat-input"><input type="text" class="form-control st-q" ' +
          'maxlength="3000" placeholder="' + __("Posez votre question...") + '">' +
          '<button class="btn btn-primary st-send">' + __("Envoyer") + "</button></div></div>" +
      "</div>").appendTo(this.page.main);
    this.$msgs = this.$root.find(".st-chat-msgs");
    this.$input = this.$root.find(".st-q");
    this.$root.find(".st-quick").on("click", (e) => this.ask($(e.currentTarget).text()));
    this.$root.find(".st-send").on("click", () => this.send());
    this.$input.on("keydown", (e) => { if (e.key === "Enter") this.send(); });
  }
 
  send() {
    const q = this.$input.val();
    this.$input.val("");
    this.ask(q);
  }
 
  scroll() { this.$msgs.scrollTop(this.$msgs[0].scrollHeight); }
 
  add_user(text) {
    $('<div class="st-msg st-msg-user"></div>').text(text).appendTo(this.$msgs);
    this.scroll();
  }
 
  add_bot(text, sources, suggest) {
    const esc = frappe.utils.escape_html;
    let html = esc(text).replace(/\n/g, "<br>");
    if (sources.length) {
      html += "<div>" + sources.map((s) => {
        const label = esc(s.title || s.id);
        return s.type === "help_article"
          ? '<a class="st-src" href="/app/help-article/' + encodeURIComponent(s.id) + '">' + label + "</a>"
          : '<span class="st-src">' + label + "</span>";
      }).join("") + "</div>";
      html += '<div class="mt-2"><button class="btn btn-xs btn-default st-up">&#128077;</button> ' +
              '<button class="btn btn-xs btn-default st-down">&#128078;</button></div>';
    }
    if (suggest) {
      html += '<div class="mt-2"><button class="btn btn-primary btn-xs st-new">' +
              __("Créer un ticket") + "</button></div>";
    }
    const $m = $('<div class="st-msg st-msg-bot"></div>').html(html).appendTo(this.$msgs);
    $m.find(".st-new").on("click", () => frappe.new_doc("Issue", {
      subject: this.last_question.slice(0, 140), description: this.last_question,
    }));
    $m.find(".st-up, .st-down").on("click", () => frappe.show_alert(__("Merci pour votre avis")));
    this.scroll();
    return $m;
  }
 
  ask(question) {
    question = (question || "").trim();
    if (!question || this.busy) return;
    this.busy = true;
    this.last_question = question;
    this.add_user(question);
    const $wait = this.add_bot(__("Réflexion en cours..."), [], false);
    frappe.call({
      method: "smart_ticket.api.ask_assistant",
      args: { message: question, conversation_id: this.cid },
      callback: (r) => {
        this.busy = false;
        $wait.remove();
        const d = r.message || {};
        this.cid = d.conversation_id || this.cid;
        this.add_bot(d.answer || "", d.sources || [], !!d.suggest_ticket);
      },
      error: () => {
        this.busy = false;
        $wait.remove();
        this.add_bot(__("Une erreur est survenue. Vous pouvez créer un ticket."), [], true);
      },
    });
  }
}
