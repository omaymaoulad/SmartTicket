frappe.pages["knowledge-base"].on_page_load = function (wrapper) {

    // 1. Initialisation de la page
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("Base de connaissances"),
        single_column: true
    });

    // Conteneur principal
    const $container = $(`
        <div class="knowledge-base-container">

            <div class="kb-header">
                <h3>Base de connaissances</h3>
                <p class="text-muted">
                    Retrouvez rapidement les procédures et solutions
                    aux problèmes informatiques.
                </p>
            </div>

            <div class="kb-toolbar">
                <div class="kb-search">
                    <input
                        type="text"
                        class="form-control"
                        id="kb-search-input"
                        placeholder="Rechercher une procédure..."
                    >
                </div>

                <button class="btn btn-primary" id="kb-new-article">
                    <i class="fa fa-plus"></i>
                    Nouvel article
                </button>
            </div>

            <div id="kb-search-results"></div>

            <div class="kb-section">
                <h4>Catégories</h4>
                <div id="kb-categories" class="row"></div>
            </div>

            <div class="kb-section">
                <h4>Articles populaires</h4>
                <div id="kb-popular"></div>
            </div>

        </div>
    `);

    $(page.body).append($container);

    // 2. Chargement initial
    load_knowledge_base();

    // 3. Recherche
    let search_timeout = null;

    $container.on("input", "#kb-search-input", function () {

        const query = $(this).val().trim();

        clearTimeout(search_timeout);

        search_timeout = setTimeout(function () {

            if (query.length === 0) {
                $("#kb-search-results").empty();
                load_knowledge_base();
                return;
            }

            search_articles(query);

        }, 400);
    });

    // 4. Bouton Nouvel article
    $container.on("click", "#kb-new-article", function () {

        if (!frappe.model.can_create("Help Article")) {
            frappe.msgprint(
                __("Vous n'avez pas la permission de créer un article.")
            );
            return;
        }

        frappe.new_doc("Help Article");
    });

    // 5. Charger les catégories et les articles populaires
    function load_knowledge_base() {

        $("#kb-categories").html(
            `<div class="text-muted">Chargement des catégories...</div>`
        );

        $("#kb-popular").html(
            `<div class="text-muted">Chargement des articles...</div>`
        );

        frappe.call({
            method: "smart_ticket.api.get_kb_overview",

            callback: function (response) {

                if (response.exc) {
                    show_error();
                    return;
                }

                const data = response.message || {};

                render_categories(data.categories || []);
                render_popular_articles(data.popular || []);
            },

            error: function () {
                show_error();
            }
        });
    }

    // 6. Afficher les catégories
    function render_categories(categories) {

        const $categories = $("#kb-categories");

        $categories.empty();

        if (categories.length === 0) {

            $categories.html(`
                <div class="col-12">
                    <p class="text-muted">
                        Aucune catégorie publiée.
                    </p>
                </div>
            `);

            return;
        }

        categories.forEach(function (category) {

            const name = category.name || "";
            const count = category.count || 0;

            const $card = $(`
                <div class="col-md-4 col-sm-6 mb-3">
                    <div class="st-kpi kb-category-card"
                         role="button"
                         tabindex="0">

                        <div class="kb-category-icon">
                            <i class="fa fa-folder-open"></i>
                        </div>

                        <div class="kb-category-name">
                            ${frappe.utils.escape_html(name)}
                        </div>

                        <div class="kb-category-count">
                            ${count} article(s)
                        </div>

                    </div>
                </div>
            `);

            // Clic sur une catégorie
            $card.find(".kb-category-card").on("click", function () {

                frappe.set_route(
                    "List",
                    "Help Article",
                    { category: name }
                );

            });

            // Navigation clavier
            $card.find(".kb-category-card").on("keydown", function (event) {

                if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    frappe.set_route(
                        "List",
                        "Help Article",
                        { category: name }
                    );
                }

            });

            $categories.append($card);
        });
    }

    // 7. Afficher les articles populaires
    function render_popular_articles(articles) {

        const $popular = $("#kb-popular");

        $popular.empty();

        if (articles.length === 0) {

            $popular.html(`
                <p class="text-muted">
                    Aucun article populaire pour le moment.
                </p>
            `);

            return;
        }

        articles.forEach(function (article) {

            const $item = $(`
                <div class="kb-article-item">
                    <div class="kb-article-icon">
                        <i class="fa fa-file-text-o"></i>
                    </div>

                    <div class="kb-article-title">
                        ${frappe.utils.escape_html(article.title || "")}
                    </div>

                    <div class="kb-article-arrow">
                        <i class="fa fa-chevron-right"></i>
                    </div>
                </div>
            `);

            $item.on("click", function () {

                frappe.set_route(
                    "Form",
                    "Help Article",
                    article.name
                );

            });

            $popular.append($item);
        });
    }

    // 8. Rechercher des articles
    function search_articles(query) {

        $("#kb-search-results").html(
            `<p class="text-muted">Recherche en cours...</p>`
        );

        frappe.call({

            method: "smart_ticket.api.get_kb_overview",

            args: {
                query: query
            },

            callback: function (response) {

                if (response.exc) {
                    $("#kb-search-results").html(
                        `<p class="text-danger">Erreur pendant la recherche.</p>`
                    );
                    return;
                }

                const articles = response.message?.results || [];

                render_search_results(articles, query);
            },

            error: function () {
                $("#kb-search-results").html(
                    `<p class="text-danger">Impossible d'effectuer la recherche.</p>`
                );
            }
        });
    }

    // 9. Afficher les résultats de recherche
    function render_search_results(articles, query) {

        const $results = $("#kb-search-results");

        $results.empty();

        $results.append(`
            <div class="kb-section">
                <h4>
                    Résultats pour :
                    ${frappe.utils.escape_html(query)}
                </h4>
            </div>
        `);

        if (articles.length === 0) {

            $results.append(`
                <p class="text-muted">
                    Aucun article trouvé.
                </p>
            `);

            return;
        }

        articles.forEach(function (article) {

            const $item = $(`
                <div class="kb-article-item">

                    <div class="kb-article-icon">
                        <i class="fa fa-file-text-o"></i>
                    </div>

                    <div class="kb-article-info">
                        <strong>
                            ${frappe.utils.escape_html(article.title || "")}
                        </strong>

                        <small class="text-muted">
                            ${frappe.utils.escape_html(article.category || "")}
                        </small>
                    </div>

                    <div class="kb-article-arrow">
                        <i class="fa fa-chevron-right"></i>
                    </div>

                </div>
            `);

            $item.on("click", function () {

                frappe.set_route(
                    "Form",
                    "Help Article",
                    article.name
                );

            });

            $results.append($item);
        });
    }

    // 10. Afficher les erreurs
    function show_error() {

        $("#kb-categories").html(`
            <p class="text-danger">
                Impossible de charger les catégories.
            </p>
        `);

        $("#kb-popular").empty();

    }

};