/**
 * CompetitorIQ Dashboard — Interactive App Logic
 * Loads and renders competitoriq_output.json with rich visualisations.
 */

(function () {
    "use strict";

    let DATA = null;

    // ─── DOM Refs ──────────────────────────────────────────────
    const $ = (sel, ctx = document) => ctx.querySelector(sel);
    const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];

    const fileInput = $("#file-input");
    const btnLoad = $("#btn-load");
    const btnHeroLoad = $("#btn-hero-load");
    const btnEmptyLoad = $("#btn-empty-load");
    const btnDemo = $("#btn-demo");
    const dashboard = $("#dashboard");
    const emptyState = $("#empty-state");

    // ─── File Loading ─────────────────────────────────────────
    function initFileLoaders() {
        [btnLoad, btnHeroLoad, btnEmptyLoad].forEach((btn) => {
            if (btn) btn.addEventListener("click", () => fileInput.click());
        });

        fileInput.addEventListener("change", (e) => {
            const file = e.target.files[0];
            if (!file) return;
            const reader = new FileReader();
            reader.onload = (ev) => {
                try {
                    DATA = JSON.parse(ev.target.result);
                    renderAll(DATA);
                } catch (err) {
                    alert("Invalid JSON file: " + err.message);
                }
            };
            reader.readAsText(file);
        });

        if (btnDemo) {
            btnDemo.addEventListener("click", () => {
                loadDataFromServer();
            });
        }
    }

    // ─── Auto-load data from server ───────────────────────────
    function loadDataFromServer() {
        const paths = [
            "output/competitoriq_output.json",
            "../output/competitoriq_output.json",
            "/output/competitoriq_output.json",
        ];

        function tryNext(i) {
            if (i >= paths.length) {
                console.log("Auto-load: no data file found, user can load manually.");
                return;
            }
            fetch(paths[i])
                .then((r) => {
                    if (!r.ok) throw new Error("not found");
                    return r.json();
                })
                .then((data) => {
                    DATA = data;
                    renderAll(DATA);
                })
                .catch(() => tryNext(i + 1));
        }
        tryNext(0);
    }

    // ─── Render All ───────────────────────────────────────────
    function renderAll(data) {
        dashboard.classList.remove("hidden");
        emptyState.classList.add("hidden");
        if (document.getElementById("hero")) {
            document.getElementById("hero").style.minHeight = "auto";
            document.getElementById("hero").style.paddingBottom = "0";
        }

        renderStats(data);
        renderBrand(data.brand_profile);
        renderCompetitors(data.competitor_analysis);
        renderGaps(data.gap_analysis);
        renderIdeas(data.content_ideas);
        renderCalendar(data.execution_plan);
        renderHashtags(data.execution_plan);
        renderKPIs(data.execution_plan);
        initFilters();
        initNavHighlight();
    }

    // ─── Hero Stats ───────────────────────────────────────────
    function renderStats(data) {
        const compCount = Object.keys(data.competitor_data_summary || {}).length;
        const ideas = data.content_ideas?.content_ideas || [];
        const weeks =
            (data.execution_plan?.execution_plan || data.execution_plan)
                ?.weekly_calendar?.length || 4;

        let hashtagCount = 0;
        ideas.forEach((i) => (hashtagCount += (i.hashtags || []).length));

        animateNumber("stat-competitors", compCount);
        animateNumber("stat-ideas", ideas.length);
        animateNumber("stat-hashtags", hashtagCount);
        animateNumber("stat-weeks", weeks);
    }

    function animateNumber(id, target) {
        const el = document.getElementById(id);
        if (!el) return;
        let current = 0;
        const step = Math.ceil(target / 30);
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            el.textContent = current;
        }, 30);
    }

    // ─── Brand Profile ────────────────────────────────────────
    function renderBrand(brand) {
        if (!brand) return;
        $("#brand-name").textContent = brand.name || "—";
        $("#brand-description").textContent = brand.description || "—";

        const urlEl = $("#brand-url");
        urlEl.textContent = brand.website || "—";
        urlEl.href = brand.website || "#";

        renderTags(
            "#brand-pillars",
            brand.content_pillars || [],
            ["tag-cyan", "tag-purple", "tag-green", "tag-orange", "tag-pink"]
        );
        renderTags(
            "#brand-differentiators",
            brand.differentiators || [],
            ["tag-green", "tag-cyan"]
        );
    }

    function renderTags(selector, items, classes = []) {
        const container = $(selector);
        if (!container) return;
        container.innerHTML = items
            .map((item, i) => {
                const cls = classes.length
                    ? classes[i % classes.length]
                    : "";
                return `<span class="tag ${cls}">${escHtml(item)}</span>`;
            })
            .join("");
    }

    // ─── Competitors ──────────────────────────────────────────
    function renderCompetitors(analysis) {
        if (!analysis) return;

        const overview =
            analysis.overview || "Competitor analysis data loaded.";
        $("#comp-overview").textContent = overview;

        const container = $("#competitor-cards");
        const profiles = analysis.competitor_profiles || [];

        container.innerHTML = profiles
            .map(
                (comp) => `
            <div class="glass-card comp-card">
                <div class="comp-name">${escHtml(comp.name || "Competitor")}</div>

                <div class="comp-section-label">Strengths</div>
                <ul class="comp-list">
                    ${(comp.strengths || [])
                        .slice(0, 4)
                        .map((s) => `<li>${escHtml(s)}</li>`)
                        .join("")}
                </ul>

                <div class="comp-section-label">Weaknesses</div>
                <ul class="comp-list">
                    ${(comp.weaknesses || [])
                        .slice(0, 4)
                        .map((w) => `<li>${escHtml(w)}</li>`)
                        .join("")}
                </ul>

                <div class="comp-section-label">Content Themes</div>
                <div class="tag-list" style="margin-top:6px">
                    ${(comp.content_themes || [])
                        .slice(0, 5)
                        .map((t) => `<span class="tag tag-purple">${escHtml(t)}</span>`)
                        .join("")}
                </div>

                <div class="comp-section-label">Top Formats</div>
                <div class="tag-list" style="margin-top:6px">
                    ${(comp.top_performing_formats || [])
                        .slice(0, 4)
                        .map((f) => `<span class="tag tag-cyan">${escHtml(f)}</span>`)
                        .join("")}
                </div>
            </div>
        `
            )
            .join("");
    }

    // ─── Gaps ─────────────────────────────────────────────────
    function renderGaps(gaps) {
        if (!gaps) return;
        const container = $("#gap-cards");
        const topics = gaps.untapped_topics || [];

        container.innerHTML = topics
            .map(
                (gap) => `
            <div class="glass-card gap-card">
                <div class="gap-topic">${escHtml(gap.topic || "—")}</div>
                <div class="gap-reason">${escHtml(gap.why_it_matters || "")}</div>
                <div class="gap-meta">
                    <span class="impact-badge impact-${(gap.potential_impact || "medium").toLowerCase()}">
                        ${escHtml(gap.potential_impact || "Medium")} impact
                    </span>
                    ${(gap.platforms || [])
                        .map(
                            (p) =>
                                `<span class="tag" style="font-size:11px">${escHtml(p)}</span>`
                        )
                        .join("")}
                </div>
            </div>
        `
            )
            .join("");
    }

    // ─── Ideas ────────────────────────────────────────────────
    function renderIdeas(ideasObj) {
        if (!ideasObj) return;
        const ideas = ideasObj.content_ideas || [];
        const container = $("#idea-cards");

        container.innerHTML = ideas
            .map((idea, i) => {
                const score = idea.viral_potential_score || 0;
                const scoreClass =
                    score >= 8 ? "high" : score >= 6 ? "medium" : "low";
                const platform = (idea.platform || "").toLowerCase();
                const platformClass = `platform-${platform}`;

                return `
                <div class="glass-card idea-card" data-platform="${platform}">
                    <div class="idea-header">
                        <span class="idea-number">#${i + 1}</span>
                        <span class="idea-score ${scoreClass}">🔥 ${score}/10</span>
                    </div>
                    <div class="idea-platform-badge ${platformClass}">
                        ${escHtml(idea.platform || "")} • ${escHtml(idea.format || "")}
                    </div>
                    <div class="idea-title">${escHtml(idea.title || "Untitled")}</div>
                    <div class="idea-brief">${escHtml(idea.content_brief || "")}</div>

                    <div class="idea-caption">
                        <div class="idea-caption-label">Ready-to-Post Caption</div>
                        <button class="copy-btn" onclick="copyCaption(this)">📋 Copy</button>
                        <div class="caption-text">${escHtml(idea.ready_to_post_caption || "—")}</div>
                    </div>

                    <div class="tag-list" style="margin-bottom:12px">
                        ${(idea.hashtags || [])
                            .slice(0, 8)
                            .map((h) => `<span class="tag hashtag-tag">${escHtml(h)}</span>`)
                            .join("")}
                    </div>

                    <div class="idea-footer">
                        <span>🕐 ${escHtml(idea.best_posting_time || "—")}</span>
                        <span>🎯 ${escHtml(idea.why_it_will_trend || "")}</span>
                    </div>
                </div>`;
            })
            .join("");
    }

    // ─── Calendar ─────────────────────────────────────────────
    function renderCalendar(planObj) {
        if (!planObj) return;
        const plan = planObj.execution_plan || planObj;
        const strategy = plan.strategy_summary || "";
        const weeks = plan.weekly_calendar || [];

        $("#strategy-summary").textContent = strategy;
        const container = $("#calendar-weeks");

        container.innerHTML = weeks
            .map(
                (week) => `
            <div class="glass-card week-card">
                <div class="week-header">
                    <span class="week-label">Week ${week.week || "?"}</span>
                    <span class="week-theme">${escHtml(week.theme || "")}</span>
                </div>
                ${(week.posts || [])
                    .map((post) => {
                        const platform = (post.platform || "").toLowerCase();
                        const platformClass = `platform-${platform}`;
                        return `
                        <div class="day-row">
                            <span class="day-name">${escHtml(post.day || "—")}</span>
                            <span class="day-platform ${platformClass}">${escHtml(post.platform || "—")}</span>
                            <span class="day-time">${escHtml(post.posting_time || "")}</span>
                            <span class="day-actions">${(post.action_items || [])
                                .slice(0, 2)
                                .map((a) => escHtml(a))
                                .join(" · ")}</span>
                        </div>`;
                    })
                    .join("")}
            </div>
        `
            )
            .join("");
    }

    // ─── Hashtags ─────────────────────────────────────────────
    function renderHashtags(planObj) {
        if (!planObj) return;
        const plan = planObj.execution_plan || planObj;
        const hashtagStrategy = plan.hashtag_strategy || {};
        const container = $("#hashtag-groups");

        const tagColors = {
            branded: "tag-pink",
            industry: "tag-cyan",
            trending: "tag-orange",
            engagement: "tag-green",
        };

        let html = "";
        for (const [category, tags] of Object.entries(hashtagStrategy)) {
            if (Array.isArray(tags)) {
                const color = tagColors[category] || "";
                html += `
                    <div class="glass-card hashtag-card">
                        <div class="hashtag-category">${escHtml(category)}</div>
                        <div class="tag-list">
                            ${tags
                                .map(
                                    (t) =>
                                        `<span class="tag hashtag-tag ${color}" onclick="copyText('${escAttr(t)}')">${escHtml(t)}</span>`
                                )
                                .join("")}
                        </div>
                    </div>`;
            } else if (typeof tags === "object") {
                // Platform-specific hashtags
                for (const [sub, subTags] of Object.entries(tags)) {
                    if (Array.isArray(subTags)) {
                        html += `
                            <div class="glass-card hashtag-card">
                                <div class="hashtag-category">${escHtml(category)} — ${escHtml(sub)}</div>
                                <div class="tag-list">
                                    ${subTags
                                        .map(
                                            (t) =>
                                                `<span class="tag hashtag-tag tag-purple" onclick="copyText('${escAttr(t)}')">${escHtml(t)}</span>`
                                        )
                                        .join("")}
                                </div>
                            </div>`;
                    }
                }
            }
        }
        container.innerHTML = html;
    }

    // ─── KPIs ─────────────────────────────────────────────────
    function renderKPIs(planObj) {
        if (!planObj) return;
        const plan = planObj.execution_plan || planObj;
        const kpis = plan.kpis || [];
        const container = $("#kpi-cards");

        container.innerHTML = kpis
            .map(
                (kpi) => `
            <div class="glass-card kpi-card">
                <div class="kpi-metric">${escHtml(kpi.metric || "—")}</div>
                <div class="kpi-target">${escHtml(kpi.target || "—")}</div>
                <div class="kpi-measurement">${escHtml(kpi.measurement || "")}</div>
            </div>
        `
            )
            .join("");
    }

    // ─── Filters ──────────────────────────────────────────────
    function initFilters() {
        const filterBtns = $$("#idea-filters .filter-btn");
        const ideaCards = $$("#idea-cards .idea-card");

        filterBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
                filterBtns.forEach((b) => b.classList.remove("active"));
                btn.classList.add("active");

                const filter = btn.dataset.filter;
                ideaCards.forEach((card) => {
                    if (filter === "all" || card.dataset.platform === filter) {
                        card.classList.remove("hidden");
                    } else {
                        card.classList.add("hidden");
                    }
                });
            });
        });
    }

    // ─── Nav Highlight ────────────────────────────────────────
    function initNavHighlight() {
        const sections = $$(
            "#overview, #competitors, #gaps, #ideas, #calendar, #hashtags"
        );
        const navLinks = $$(".nav-link");

        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        const id = entry.target.id;
                        navLinks.forEach((link) => {
                            link.classList.toggle(
                                "active",
                                link.dataset.section === id
                            );
                        });
                    }
                });
            },
            { rootMargin: "-20% 0px -70% 0px" }
        );

        sections.forEach((s) => observer.observe(s));
    }

    // ─── Helpers ──────────────────────────────────────────────
    function escHtml(str) {
        if (!str) return "";
        const div = document.createElement("div");
        div.textContent = String(str);
        return div.innerHTML;
    }

    function escAttr(str) {
        return String(str).replace(/'/g, "\\'").replace(/"/g, "&quot;");
    }

    // Global copy functions
    window.copyCaption = function (btn) {
        const container = btn.closest(".idea-caption");
        const text = container.querySelector(".caption-text").textContent;
        navigator.clipboard.writeText(text).then(() => {
            btn.textContent = "✅ Copied!";
            setTimeout(() => (btn.textContent = "📋 Copy"), 1500);
        });
    };

    window.copyText = function (text) {
        navigator.clipboard.writeText(text).then(() => {
            // Brief visual feedback could be added
        });
    };

    // ─── Init ─────────────────────────────────────────────────
    initFileLoaders();
    // Auto-load data on page load (works on Vercel / any HTTP server)
    loadDataFromServer();

})();
