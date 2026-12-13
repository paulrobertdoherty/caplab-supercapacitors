'use strict';
const D = window.study;
const el = id => document.getElementById(id);
const fmt = (x,n=2) => Number(x).toFixed(n);
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;')
    .replaceAll('>','&gt;').replaceAll('"','&quot;');
const cases = {
    reference: 'Reference', light: 'Thin hardware', lean: 'Reduced fill',
    reserve: 'Lower ion reserve', stress: 'Stress test'
};
const fill = {ions:'ion inventory', wetting:'pore wetting', injection:'study injection volume'};
const parts = [
    ['active_g','Active carbon','#10776b'],
    ['electrolyte_g','Electrolyte','#5683bb'],
    ['collectors_g','Aluminum collectors','#e4ab4f'],
    ['separator_g','Separator','#8d81c3'],
    ['additives_g','Binder & additives','#b47554'],
    ['package_g','Pouch','#637983'],
    ['tabs_g','Tabs','#a3b5bb']
];
let scenario = Object.keys(D.config.scenarios)[0];
let rows = [];
function source(code) {
    return '<a href="SOURCES.md#'+encodeURIComponent(code.toLowerCase())+'">'+esc(code)+' ↗</a>';
}
function refresh() {
    const s = D.config.scenarios[scenario];
    const c = D.counts.find(x => x.scenario === scenario);
    rows = D[el('scope').value].filter(r => r.scenario === scenario);
    el('cases').replaceChildren();
    for (const key of Object.keys(D.config.scenarios)) {
        const btn = document.createElement('button');
        btn.textContent = cases[key] || key;
        btn.setAttribute('aria-pressed', key === scenario);
        btn.onclick = () => {scenario = key; refresh();};
        el('cases').append(btn);
    }
    el('assumptions').textContent = [
        'Al foil ≥ '+s.foil_min+' µm', 'separator ≥ '+s.sep_min+' µm',
        s.ions+'× ion inventory', fmt(s.wet,2)+'× pore volume',
        s.keep_fill ? 'published fill floor for M-rGO' : 'assumes M-rGO works with less electrolyte',
        fmt(100*s.voltage,0)+'% voltage', fmt(100*s.retention,0)+'% capacitance'
    ].join('  ·  ');
    el('rank').replaceChildren();
    rows.forEach((r,i) => {
        const p = D.materials[r.id];
        const btn = document.createElement('button');
        btn.innerHTML = '<div class="rowTop"><span>'+esc(p.carbon)+'</span><b>'+fmt(r.Wh_kg)+'</b></div>'+
            '<small>'+esc(r.id)+' · '+esc(r.volts)+' V · '+esc(r.loading_mg_cm2)+' mg/cm²'+
            (r.matched === 'True' ? '' : ' · projected loading')+'</small>'+
            '<div class="track"><i style="width:'+fmt(100*r.Wh_kg/rows[0].Wh_kg)+'%"></i></div>';
        btn.onclick = () => select(i);
        el('rank').append(btn);
    });
    el('count').textContent = rows.length+' profiles shown. Across all loadings, '+
        c.feasible.toLocaleString('en-US')+' of '+c.evaluated.toLocaleString('en-US')+
        ' grid points met the geometric limits. Select a row to inspect its mass budget.';
    if (rows.length) select(0);
    else {
        el('details').textContent = 'No published loading fits this scenario.';
        el('mix').replaceChildren();
        el('curve').replaceChildren();
    }
}

function select(i) {
    Array.from(el('rank').children).forEach((b,j) => b.setAttribute('aria-pressed',j===i));
    const r = rows[i], p = D.materials[r.id];
    const stat = (x,unit) => '<div><b>'+fmt(x)+'</b><small>'+unit+'</small></div>';
    el('details').innerHTML = source(p.source)+'<p class="kicker">Model · '+esc(r.id)+'</p>'+
        '<h2>'+esc(p.carbon)+'</h2>'+esc(D.liquids[p.electrolyte].name)+
        '<div class="stats">'+stat(r.Wh_kg,'Wh/kg')+stat(r.Wh,'Wh per cell')+stat(r.mass_g,'grams')+'</div>'+
        '<p>'+esc(r.gaps)+' gaps · '+esc(r.foils)+' foils at '+esc(r.foil_um)+' µm · '+esc(r.separator)+
        ' µm separator · '+fmt(r.core_mm)+' mm core</p>'+
        '<p class="foot">'+(r.matched === 'True' ? 'Loading reported in a source study. ' :
        'Capacitance at this loading is unverified. ')+
        'The complete pouch is a projection. No rate or lifetime guarantee.</p>';
    const list = parts.filter(([key]) => Number(r[key])>0);
    el('mix').innerHTML = '<h2>Where the mass goes</h2><div class="stack">'+
        list.map(([k,,color]) => '<i style="background:'+color+';width:'+fmt(r[k]/r.mass_g*100)+'%"></i>').join('')+
        '</div>'+list.map(([k,name,color]) => '<div class="amount"><span><i style="background:'+color+
        '"></i>'+name+'</span><b>'+fmt(r[k])+' g</b></div>').join('')+
        '<p class="foot">The '+fill[r.fill_limit]+' sets the minimum fill of '+fmt(r.fill_ml_g,3)+
        ' mL/g of active material. The active films account for '+fmt(r.active_pct,1)+'% of total mass.</p>';
    const points = D.curves.filter(([sc,id]) => sc===scenario && id===r.id);
    const xMax = points[points.length-1][2], yMax = Math.ceil(Math.max(...points.map(t=>t[3]))/5)*5;
    const path = points.map(([,,x,y]) => [35+380*(x-1)/(xMax-1 || 1),124-106*y/yMax]);
    const label = (x,y,t,anchor='end') => '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+
        '" fill="#526874" font-size="12">'+t+'</text>';
    const plot = '<svg viewBox="0 0 440 155" role="img" aria-label="Best pouch Wh/kg by active loading">'+
        [0,0.5,1].map(v => '<path stroke="#dbe5e6" d="M35 '+(124-v*106)+'h380"/>'+
            label(27,128-v*106,v*yMax)).join('')+
        '<polyline points="'+path.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="#087365" stroke-width="3"/>'+
        '<circle cx="'+(35+380*(r.loading_mg_cm2-1)/(xMax-1||1))+'" cy="'+(124-106*r.Wh_kg/yMax)+
        '" r="5" fill="#087365"/>'+label(35,147,'1','middle')+
        (xMax>1 ? label(415,147,fmt(xMax,1),'middle') : '')+label(225,147,'mg/cm² per face','middle')+'</svg>';
    el('curve').innerHTML = '<div class="barTitle"><h2>Effect of loading</h2><span>Wh/kg</span></div>'+plot+
        '<p class="foot">The dot marks the selected loading. The full sweep holds specific capacitance constant while changing film mass. Intermediate values are projections.</p>';
}

for (const kind of ['carbon','lithium-ion']) {
    const section = document.createElement('section');
    section.innerHTML = '<p class="eyebrow">'+(kind==='carbon'?'Carbon capacitors':'Lithium-ion hybrids')+'</p>'+
        D.benchmarks.filter(b => b.type===kind).sort((a,b)=>b.Wh_kg-a.Wh_kg).map(b =>
        '<div class="amount"><span>'+esc(b.configuration)+'<small>'+esc(b.basis)+' · '+source(b.source)+
        '</small></span><b>'+esc(b.Wh_kg)+' Wh/kg</b></div>').join('');
    el('observed').append(section);
}
el('scope').onchange = refresh;
refresh();
