
frappe.pages['smart-ticket-test'].on_page_load = function(wrapper) {
    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Smart Ticket',
        single_column: true
    });

    $(page.main).html(`
        <div style="padding: 30px;">
            <h2>Bienvenue dans Smart Ticket !</h2>
            <p>Votre application fonctionne correctement.</p>

            <div style="
                background: #e8f5e9;
                padding: 20px;
                border-radius: 10px;
                margin-top: 20px;
            ">
                <h3>Test réussi !</h3>
                <p>La page Smart Ticket est chargée avec succès.</p>
            </div>
        </div>
    `);
};
