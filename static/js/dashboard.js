/* Ecommerce dashboard: renders KPI cards, charts and tables from #nx-data. */
(function () {
    'use strict';

    var dataEl = document.getElementById('nx-data');
    var root = document.getElementById('nx-dash');
    if (!dataEl || !root || typeof Chart === 'undefined') return;

    var D = JSON.parse(dataEl.textContent);
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var PALETTE = ['#8b5cf6', '#22d3ee', '#fb923c', '#34d399', '#f472b6', '#64748b'];
    var state = { metric: D.metrics[0].key, range: '30d', bar: 'signups', tab: 'registrations', query: '' };
    var charts = {};

    /* ---------- helpers ---------- */
    function $(sel) { return root.querySelector(sel); }
    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
        });
    }
    function metric(key) { return D.metrics.filter(function (m) { return m.key === key; })[0]; }
    function money(v) { return D.currency + Math.round(v).toLocaleString(); }
    function money2(v) { return D.currency + Number(v).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
    function fmt(m, v) { return m.format === 'currency' ? money(v) : Math.round(v).toLocaleString(); }
    function compact(v) { return new Intl.NumberFormat(undefined, { notation: 'compact', maximumFractionDigits: 1 }).format(v); }
    function cssVar(n) { return getComputedStyle(root).getPropertyValue(n).trim(); }
    function hexA(hex, a) {
        var n = parseInt(hex.slice(1), 16);
        return 'rgba(' + (n >> 16) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
    }
    function hue(str) { var h = 0; for (var i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) % 360; return h; }
    function initials(name) {
        var p = String(name).trim().split(/\s+/);
        return ((p[0] || '?')[0] + (p.length > 1 ? p[p.length - 1][0] : '')).toUpperCase();
    }
    function fmtDate(iso) {
        var d = new Date(iso + 'T00:00:00');
        return isNaN(d) ? iso : d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
    }
    function show(id, on) { var n = $(id); if (n) n.hidden = !on; }
    function setOn(group, attr, value) {
        group.querySelectorAll('button').forEach(function (b) { b.classList.toggle('is-on', b.getAttribute(attr) === value); });
    }
    function peakRadius(values) {
        var max = Math.max.apply(null, values), done = false;
        return values.map(function (v) { if (!done && v === max && max > 0) { done = true; return 5; } return 0; });
    }

    /* ---------- header ---------- */
    function renderHeader() {
        var s = D.summary;
        $('#nx-summary').innerHTML =
            '<span class="nx-pill"><b>' + s.customers.toLocaleString() + '</b> customers</span>' +
            '<span class="nx-pill"><b>' + s.products.toLocaleString() + '</b> products</span>' +
            '<span class="nx-pill' + (s.low_stock ? ' warn' : '') + '"><b>' + s.low_stock.toLocaleString() + '</b> low stock</span>';
        show('#nx-demo-badge', D.any_demo);
        $('#nx-refresh').addEventListener('click', function () {
            this.classList.add('spin');
            setTimeout(function () { window.location.reload(); }, 350);
        });
    }

    /* ---------- KPI cards ---------- */
    function sparkSVG(values, color, id) {
        var w = 120, h = 40, p = 3;
        var max = Math.max.apply(null, values), min = Math.min.apply(null, values), span = (max - min) || 1;
        var pts = values.map(function (v, i) {
            return [p + i * (w - 2 * p) / (values.length - 1 || 1), h - p - ((v - min) / span) * (h - 2 * p)];
        });
        var d = 'M' + pts[0][0] + ',' + pts[0][1];
        for (var i = 1; i < pts.length; i++) {
            var a = pts[i - 1], b = pts[i], cx = (a[0] + b[0]) / 2;
            d += ' C' + cx + ',' + a[1] + ' ' + cx + ',' + b[1] + ' ' + b[0] + ',' + b[1];
        }
        var area = d + ' L' + pts[pts.length - 1][0] + ',' + h + ' L' + pts[0][0] + ',' + h + ' Z';
        return '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="none" aria-hidden="true">' +
            '<defs><linearGradient id="nx-sg-' + id + '" x1="0" y1="0" x2="0" y2="1">' +
            '<stop offset="0" stop-color="' + color + '" stop-opacity=".35"/>' +
            '<stop offset="1" stop-color="' + color + '" stop-opacity="0"/></linearGradient></defs>' +
            '<path d="' + area + '" fill="url(#nx-sg-' + id + ')"/>' +
            '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="2" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>';
    }
    function countUp(node, m) {
        if (reduce) { node.textContent = fmt(m, m.value); return; }
        var t0 = null;
        function step(ts) {
            if (t0 === null) t0 = ts;
            var p = Math.min((ts - t0) / 900, 1), e = 1 - Math.pow(1 - p, 3);
            node.textContent = fmt(m, m.value * e);
            if (p < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    }
    function selectMetric(key) {
        state.metric = key;
        $('#nx-kpis').querySelectorAll('.nx-kpi').forEach(function (c) {
            var on = c.getAttribute('data-key') === key;
            c.classList.toggle('is-on', on);
            c.classList.toggle('is-active', on);
            c.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        updateMain();
    }
    function renderKpis() {
        var box = $('#nx-kpis');
        D.metrics.forEach(function (m, i) {
            var d = m.delta, cls = d == null ? 'flat' : (d >= 0 ? 'up' : 'down');
            var txt = d == null ? 'new' : (d >= 0 ? '+' : '') + d.toFixed(1) + '%';
            var arrow = d == null ? '' : (d >= 0 ? ' \u2191' : ' \u2193');
            var c = document.createElement('div');
            c.className = 'nx-card nx-kpi' + (m.key === state.metric ? ' is-active' : '');
            c.style.setProperty('--c', m.color);
            c.setAttribute('role', 'button');
            c.setAttribute('tabindex', '0');
            c.setAttribute('data-key', m.key);
            c.setAttribute('aria-pressed', m.key === state.metric ? 'true' : 'false');
            c.innerHTML =
                '<div class="nx-kpi-top"><span>' + (i + 1) + '. ' + esc(m.label) + ' \u00b7 30d</span>' +
                (m.demo ? '<span class="nx-chip">Demo</span>' : '') + '</div>' +
                '<div class="nx-kpi-main"><span class="nx-kpi-value">0</span>' +
                '<span class="nx-delta ' + cls + '">' + txt + arrow + '</span></div>' +
                '<div class="nx-kpi-spark">' + sparkSVG(m.spark, m.color, m.key) + '</div>';
            c.addEventListener('click', function () { selectMetric(m.key); });
            c.addEventListener('keydown', function (e) {
                if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectMetric(m.key); }
            });
            box.appendChild(c);
            countUp(c.querySelector('.nx-kpi-value'), m);
        });
    }

    /* ---------- shared chart styling ---------- */
    function tooltip() {
        return {
            backgroundColor: cssVar('--nx-tip-bg'), titleColor: cssVar('--nx-tip-text'), bodyColor: cssVar('--nx-tip-text'),
            borderColor: cssVar('--nx-border'), borderWidth: 1, padding: 10, cornerRadius: 10, displayColors: false
        };
    }
    function baseScales(m) {
        var muted = cssVar('--nx-muted');
        return {
            x: { grid: { display: false }, border: { display: false }, ticks: { color: muted, maxTicksLimit: 8, maxRotation: 0 } },
            y: {
                beginAtZero: true, grace: '12%', border: { display: false, dash: [4, 4] }, grid: { color: cssVar('--nx-grid') },
                ticks: {
                    color: muted, maxTicksLimit: 5,
                    callback: function (v) { return (m.format === 'currency' ? D.currency : '') + compact(v); }
                }
            }
        };
    }

    /* ---------- main line chart ---------- */
    function buildMain() {
        var m = metric(state.metric), s = m.ranges[state.range];
        var ds = {
            data: s.values, borderColor: m.color, borderWidth: 2.5, tension: 0.42, fill: true,
            backgroundColor: function (c) {
                var a = c.chart.chartArea;
                if (!a) return 'transparent';
                var g = c.chart.ctx.createLinearGradient(0, a.top, 0, a.bottom);
                var col = metric(state.metric).color;
                g.addColorStop(0, hexA(col, 0.4));
                g.addColorStop(1, hexA(col, 0));
                return g;
            },
            pointRadius: peakRadius(s.values), pointHoverRadius: 6, pointBackgroundColor: m.color,
            pointBorderColor: cssVar('--nx-card-solid'), pointBorderWidth: 2, pointHitRadius: 20
        };
        var tip = tooltip();
        tip.callbacks = { label: function (c) { return fmt(metric(state.metric), c.parsed.y); } };
        charts.main = new Chart($('#nx-main'), {
            type: 'line', data: { labels: s.labels, datasets: [ds] },
            options: {
                responsive: true, maintainAspectRatio: false,
                layout: { padding: { top: 12, right: 10, left: 2, bottom: 2 } },
                interaction: { mode: 'index', intersect: false },
                animation: { duration: reduce ? 0 : 900, easing: 'easeOutQuart' },
                plugins: { legend: { display: false }, tooltip: tip },
                scales: baseScales(m)
            }
        });
        updateMainText();
    }
    function updateMainText() {
        var m = metric(state.metric), s = m.ranges[state.range];
        var total = s.values.reduce(function (a, b) { return a + b; }, 0);
        var max = Math.max.apply(null, s.values);
        var at = s.labels[s.values.indexOf(max)];
        var names = { '7d': 'Last 7 days', '30d': 'Last 30 days', '6m': 'Last 6 months' };
        $('#nx-main-title').textContent = m.label;
        $('#nx-main-sub').textContent = names[state.range];
        show('#nx-main-demo', m.demo);
        $('#nx-main-stats').innerHTML =
            '<div class="nx-stat"><span>Total</span><b>' + fmt(m, total) + '</b></div>' +
            '<div class="nx-stat"><span>Avg / ' + (state.range === '6m' ? 'month' : 'day') + '</span><b>' + fmt(m, total / s.values.length) + '</b></div>' +
            '<div class="nx-stat"><span>Peak</span><b>' + fmt(m, max) + ' <small class="nx-muted">' + esc(at) + '</small></b></div>';
    }
    function updateMain() {
        var m = metric(state.metric), s = m.ranges[state.range], c = charts.main, ds = c.data.datasets[0];
        c.data.labels = s.labels;
        ds.data = s.values;
        ds.borderColor = m.color;
        ds.pointBackgroundColor = m.color;
        ds.pointRadius = peakRadius(s.values);
        c.options.scales.y.ticks.callback = function (v) { return (m.format === 'currency' ? D.currency : '') + compact(v); };
        c.update();
        updateMainText();
    }

    /* ---------- donut ---------- */
    function setCenter(i) {
        var C = D.categories, total = C.values.reduce(function (a, b) { return a + b; }, 0);
        if (i < 0 || i == null) {
            $('#nx-dc-val').textContent = total.toLocaleString();
            $('#nx-dc-lbl').textContent = 'Total units';
        } else {
            $('#nx-dc-val').textContent = Math.round(C.values[i] / total * 100) + '%';
            $('#nx-dc-lbl').textContent = C.labels[i];
        }
    }
    function buildDonut() {
        var C = D.categories;
        charts.donut = new Chart($('#nx-donut'), {
            type: 'doughnut',
            data: {
                labels: C.labels,
                datasets: [{
                    data: C.values, backgroundColor: PALETTE.slice(0, C.values.length),
                    borderColor: cssVar('--nx-card-solid'), borderWidth: 3, hoverOffset: 8, borderRadius: 6
                }]
            },
            options: {
                cutout: '74%', maintainAspectRatio: false,
                animation: { animateRotate: !reduce, duration: reduce ? 0 : 1100 },
                plugins: { legend: { display: false }, tooltip: { enabled: false } },
                onHover: function (e, els) { setCenter(els.length ? els[0].index : -1); }
            }
        });
        setCenter(-1);
        show('#nx-donut-demo', C.demo);
    }
    function renderLegend() {
        var C = D.categories, total = C.values.reduce(function (a, b) { return a + b; }, 0);
        var ul = $('#nx-legend');
        ul.innerHTML = C.labels.map(function (l, i) {
            return '<li data-i="' + i + '"><i style="background:' + PALETTE[i] + '"></i><span class="nm">' + esc(l) +
                '</span><span class="pc">' + Math.round(C.values[i] / total * 100) + '%</span></li>';
        }).join('');
        ul.querySelectorAll('li').forEach(function (li) {
            var i = +li.getAttribute('data-i');
            li.addEventListener('mouseenter', function () {
                charts.donut.setActiveElements([{ datasetIndex: 0, index: i }]);
                charts.donut.update();
                setCenter(i);
            });
            li.addEventListener('mouseleave', function () {
                charts.donut.setActiveElements([]);
                charts.donut.update();
                setCenter(-1);
            });
        });
    }

    /* ---------- weekday bar chart ---------- */
    function barColors(values, color) {
        var max = Math.max.apply(null, values);
        return values.map(function (v) { return v === max && max > 0 ? color : hexA(color, 0.3); });
    }
    function buildBar() {
        var m = metric(state.bar), vals = D.weekday.values[state.bar];
        var tip = tooltip();
        tip.callbacks = { label: function (c) { return fmt(m, c.parsed.y); } };
        charts.bar = new Chart($('#nx-bar'), {
            type: 'bar',
            data: {
                labels: D.weekday.labels,
                datasets: [{ data: vals, backgroundColor: barColors(vals, m.color), hoverBackgroundColor: m.color, borderRadius: 8, borderSkipped: false, maxBarThickness: 38 }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                layout: { padding: { top: 12 } },
                animation: { duration: reduce ? 0 : 800, easing: 'easeOutQuart' },
                plugins: { legend: { display: false }, tooltip: tip },
                scales: baseScales(m)
            }
        });
        show('#nx-bar-demo', m.demo);
    }
    function updateBar() {
        var m = metric(state.bar), vals = D.weekday.values[state.bar], c = charts.bar, ds = c.data.datasets[0];
        ds.data = vals;
        ds.backgroundColor = barColors(vals, m.color);
        ds.hoverBackgroundColor = m.color;
        c.options.plugins.tooltip.callbacks.label = function (x) { return fmt(m, x.parsed.y); };
        c.options.scales.y.ticks.callback = function (v) { return (m.format === 'currency' ? D.currency : '') + compact(v); };
        c.update();
        show('#nx-bar-demo', m.demo);
    }

    /* ---------- tables ---------- */
    var TABS = {
        registrations: {
            head: ['Customer', 'Joined', 'Status', ''],
            num: [3],
            row: function (r) {
                var h = hue(r.name);
                return '<tr><td><div class="nx-person"><span class="nx-avatar" style="background:linear-gradient(135deg,hsl(' + h + ' 70% 55%),hsl(' + ((h + 40) % 360) + ' 70% 42%))">' +
                    esc(initials(r.name)) + '</span><div><b>' + esc(r.name) + '</b><small>' + esc(r.email) + '</small></div></div></td>' +
                    '<td class="nx-muted">' + esc(fmtDate(r.joined)) + '</td>' +
                    '<td><span class="nx-badge ' + esc(r.status) + '">' + esc(r.status.charAt(0).toUpperCase() + r.status.slice(1)) + '</span></td>' +
                    '<td class="num">' + (r.url ? '<a class="nx-open" href="' + esc(r.url) + '" title="Open"><span class="material-symbols-outlined">open_in_new</span></a>' : '') + '</td></tr>';
            }
        },
        low_stock: {
            head: ['Product', 'Category', 'Stock', 'Price'],
            num: [3],
            row: function (r) {
                var pct = Math.max(6, Math.min(100, r.stock / (D.threshold - 1) * 100));
                var col = r.stock <= 2 ? '#fb7185' : '#f59e0b';
                return '<tr><td><b>' + esc(r.name) + '</b></td><td class="nx-muted">' + esc(r.category) + '</td>' +
                    '<td><div class="nx-stockbar"><span><i style="width:' + pct + '%;background:' + col + '"></i></span><b>' + r.stock + '</b></div></td>' +
                    '<td class="num">' + money2(r.price) + '</td></tr>';
            },
            empty: 'All products are well stocked'
        },
        orders: {
            head: ['Order', 'Status', 'Payment', 'Amount'],
            num: [3],
            row: function (r) {
                var link = r.url ? '<a class="nx-open" href="' + esc(r.url) + '" title="Open order"><b>#' + r.id + '</b></a>' : '<b>#' + r.id + '</b>';
                return '<tr><td><div><b>' + link + '</b> <small class="nx-muted">' + esc(r.customer) + ' \u00b7 ' + esc(fmtDate(r.date)) + '</small></div></td>' +
                    '<td><span class="nx-badge ' + esc(r.status) + '">' + esc(r.status_label) + '</span></td>' +
                    '<td><span class="nx-badge ' + esc(r.payment) + '">' + esc(r.payment.charAt(0).toUpperCase() + r.payment.slice(1)) + '</span></td>' +
                    '<td class="num">' + money2(r.amount) + '</td></tr>';
            },
            empty: 'No orders yet'
        }
    };
    function renderTable() {
        if (!TABS[state.tab] || !D.tables[state.tab]) state.tab = 'registrations';
        var tab = TABS[state.tab], src = D.tables[state.tab], q = state.query.trim().toLowerCase();
        var rows = src.rows.filter(function (r) { return !q || JSON.stringify(r).toLowerCase().indexOf(q) !== -1; });
        var thead = '<thead><tr>' + tab.head.map(function (h, i) {
            return '<th' + (tab.num.indexOf(i) !== -1 ? ' class="num"' : '') + '>' + esc(h) + '</th>';
        }).join('') + '</tr></thead>';
        var body = rows.length ? rows.map(tab.row).join('') :
            '<tr><td class="nx-empty" colspan="' + tab.head.length + '">' + esc(q ? 'No matches' : (tab.empty || 'Nothing to show')) + '</td></tr>';
        $('#nx-table').innerHTML = thead + '<tbody>' + body + '</tbody>';
        show('#nx-table-demo', src.demo);
    }

    /* ---------- controls ---------- */
    function bindControls() {
        var range = $('#nx-range'), bar = $('#nx-bar-toggle'), tabs = $('#nx-tabs');
        setOn(range, 'data-range', state.range);
        setOn(bar, 'data-metric', state.bar);
        setOn(tabs, 'data-tab', state.tab);
        range.addEventListener('click', function (e) {
            var b = e.target.closest('button'); if (!b) return;
            state.range = b.getAttribute('data-range'); setOn(range, 'data-range', state.range); updateMain();
        });
        bar.addEventListener('click', function (e) {
            var b = e.target.closest('button'); if (!b) return;
            state.bar = b.getAttribute('data-metric'); setOn(bar, 'data-metric', state.bar); updateBar();
        });
        tabs.addEventListener('click', function (e) {
            var b = e.target.closest('button'); if (!b) return;
            state.tab = b.getAttribute('data-tab'); setOn(tabs, 'data-tab', state.tab); renderTable();
        });
        $('#nx-search').addEventListener('input', function () { state.query = this.value; renderTable(); });
    }

    /* ---------- boot + theme changes ---------- */
    function buildCharts() {
        Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
        buildMain(); buildDonut(); buildBar();
    }
    function rebuildCharts() {
        Object.keys(charts).forEach(function (k) { charts[k].destroy(); });
        buildCharts();
    }

    renderHeader();
    renderKpis();
    renderLegend();
    bindControls();
    renderTable();
    buildCharts();

    var timer;
    new MutationObserver(function () {
        clearTimeout(timer);
        timer = setTimeout(rebuildCharts, 60);
    }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
})();
