(function () {
  var D = window.TREND_DATA;
  if (!D) { document.getElementById('meta-line').textContent = '数据未生成：请先运行 python3 run.py'; return; }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function fmtTime(iso) {
    var d = new Date(iso);
    return d.toLocaleString('zh-CN', { timeZone: 'Asia/Shanghai', hour12: false,
      month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
  }
  function badges(sources) {
    return sources.map(function (s) { return '<span class="badge">' + esc(s) + '</span>'; }).join('');
  }

  var srcNames = Object.keys(D.source_latest || {});
  document.getElementById('meta-line').textContent =
    '数据源：' + srcNames.join(' / ') + '（公开 RSS）｜更新时间：' + D.generated_at_label;
  document.getElementById('src-line').textContent =
    '数据来源（公开 RSS）：' + srcNames.join('、') + '。页面数据由本地管线真实采集生成，非模拟数据。';
  document.getElementById('stat-chips').innerHTML =
    '<div class="chip"><b>' + D.stats.clusters + '</b>热点簇</div>' +
    '<div class="chip"><b>' + D.stats.cross_source_clusters + '</b>跨源传播</div>' +
    '<div class="chip"><b>' + D.stats.items_24h + '</b>24h 条目</div>';

  // ---- Rank view ----
  var rankHtml = D.clusters.slice(0, 30).map(function (c, i) {
    var first = c.items[0] || {};
    return '<div class="row">' +
      '<div class="rank' + (i < 3 ? ' top' : '') + '">' + (i + 1) + '</div>' +
      '<div class="heat"><span class="v">' + c.heat + '</span>' +
        '<div class="bar"><i style="width:' + c.heat + '%"></i></div>' +
        '<div class="meta">' + c.source_count + ' 源 · ' + c.item_count + ' 条</div></div>' +
      '<div><a class="title" href="' + esc(first.url) + '" target="_blank" rel="noopener">' +
        esc(c.title) + '</a>' +
        '<div class="meta">' + badges(c.sources) + ' 最新 ' + fmtTime(c.latest_at) + '</div>' +
        (c.summary ? '<div class="summary">' + esc(c.summary) + '</div>' : '') +
      '</div></div>';
  }).join('');
  document.getElementById('view-rank').innerHTML = rankHtml || '<div class="empty">暂无数据</div>';

  // ---- Spread view ----
  var spread = D.clusters.filter(function (c) { return c.source_count >= 2; });
  document.getElementById('view-spread').innerHTML =
    '<h2 class="sec">同一事件被 ≥2 个独立来源报道（跨源传播）</h2>' +
    (spread.map(function (c) {
      var items = c.items.map(function (it) {
        return '<li>[' + esc(it.source) + '] <a href="' + esc(it.url) +
          '" target="_blank" rel="noopener">' + esc(it.title) + '</a></li>';
      }).join('');
      return '<div class="card"><h3>' + esc(c.title) + '</h3>' +
        '<div class="meta">热度 ' + c.heat + '｜' + badges(c.sources) + '</div>' +
        (c.summary ? '<div class="summary">' + esc(c.summary) + '</div>' : '') +
        '<ul>' + items + '</ul></div>';
    }).join('') || '<div class="empty">本时段暂无跨源事件</div>');

  // ---- Trend view ----
  var max = Math.max.apply(null, D.hourly.map(function (h) { return h.count; }).concat([1]));
  var chart = D.hourly.map(function (h) {
    return '<div class="col"><i style="height:' + Math.round(h.count / max * 100) +
      '%"></i><span>' + h.label + '</span></div>';
  }).join('');
  var boxes = srcNames.map(function (name) {
    var lis = (D.source_latest[name] || []).map(function (it) {
      return '<li><a href="' + esc(it.url) + '" target="_blank" rel="noopener">' +
        esc(it.title) + '</a> <span style="color:#5b6a80">' + fmtTime(it.published_at) + '</span></li>';
    }).join('');
    return '<div class="srcbox"><h4>' + esc(name) + '</h4><ul>' + lis + '</ul></div>';
  }).join('');
  document.getElementById('view-trend').innerHTML =
    '<h2 class="sec">近 24 小时发布量（北京时间，按小时）</h2><div class="chart">' + chart + '</div>' +
    '<h2 class="sec">各来源最新条目</h2><div class="grid">' + boxes + '</div>';

  // ---- Hash routing ----
  function route() {
    var v = (location.hash || '#/rank').replace('#/', '');
    if (['rank', 'spread', 'trend'].indexOf(v) < 0) v = 'rank';
    ['rank', 'spread', 'trend'].forEach(function (name) {
      document.getElementById('view-' + name).classList.toggle('on', name === v);
    });
    document.querySelectorAll('.tabs a').forEach(function (a) {
      a.classList.toggle('on', a.getAttribute('data-view') === v);
    });
  }
  window.addEventListener('hashchange', route);
  route();
})();
