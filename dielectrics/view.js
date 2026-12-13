'use strict';
const {grid, rows, films, counts} = window.films;
const $ = id => document.getElementById(id);
const text = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const num = n => n === 0 ? '0' : n < 0.0001 ? n.toExponential(2) :
    n.toLocaleString('en-US',{maximumSignificantDigits:4});
const pair = (key, value) => '<div class="pair"><span>'+text(key)+'</span><b>'+text(value)+'</b></div>';
const names = {reference:'Reference', shared:'Shared cooling', dedicated:'Dedicated cooling',
    stress:'Lower field', high:'Higher field', limited:'100 V ceiling',
    area:'Area sensitivity',deep:'10,000 gaps'};
const bases = {
    linear:'Estimate from permittivity and breakdown field',
    liquid:'Liquid dielectric with steel plates',
    exception:'Exceptional field report',
    integral:'Estimate from a field-dependent study',
    discharge:'Estimate from a film discharge measurement'
};
for (const id of Object.keys(grid.cases)) $('case').add(new Option(names[id]||id,id));
function label(r){
    const p = films[r.id];
    const d = p.nm >= 1000 ? num(p.nm/1000)+' µm' : num(p.nm)+' nm';
    return d+' · '+p.T_K+' K · '+r.id;
}
function draw(r) {
    const p = films[r.id];
    for (const b of $('rank').children) b.setAttribute('aria-pressed',b.dataset.id===r.id);
    const stat = (x,unit) => '<div><b>'+num(x)+'</b><small>'+unit+'</small></div>';
    $('focus').innerHTML = '<p class="kicker">'+text(bases[p.basis])+'</p><h2>'+text(p.material)+'</h2>'+
        text(label(r))+'<div class="stats">'+stat(r.Wh_kg,'Wh/kg')+stat(r.Wh*1000,'mWh')+
        stat(r.mass_g,'grams')+'</div><p>'+text(r.electrode)+' · '+r.gaps+' parallel gaps · '+
        num(r.core_mm)+' mm core</p><p class="foot">'+num(r.terminal_V)+' V across the terminals. The film sees '+
        num(r.field_MV_m)+' MV/m, or '+num(r.field_fraction*100)+'% of the source field.</p>';
    $('detail').innerHTML='<h2>Mass budget</h2>'+
        pair('Dielectric',num(r.dielectric_g)+' g')+pair('Electrodes',num(r.electrodes_g)+' g')+
        pair('Package and tabs',num(r.package_g+r.tabs_g)+' g')+
        pair('Cooling allocation',num(r.cooling_g)+' g')+
        '<p class="foot">Excluding the cooling allocation, the same stack reaches '+
        num(r.cell_Wh_kg)+' Wh/kg.</p><h2>Electrode comparison</h2>'+
        (r.metal_name?pair(r.metal_name,num(r.metal)+' Wh/kg'):'')+
        (r.graphene_name?pair(r.graphene_name,num(r.graphene)+' Wh/kg'):'')+
        '<p class="foot">Best fitting geometry for each electrode family. Graphene ×N gives the number of atomic layers on each face.</p>';
    const warning = r.basis==='exception' ?
        '<p class="callout">This value extrapolates '+(r.id==='BN3-test'?'a local probe result':'an older high-field report')+
        ' to a large device. It is excluded from the principal ranking.</p>':'';
    $('context').innerHTML = '<h2>Material alone</h2>'+warning+
        pair('Source field',num(p.MV_m)+' MV/m')+
        pair('Energy at source endpoint',num(r.endpoint_J_cm3)+' J/cm³')+
        pair('Before margins or hardware',num(r.material_endpoint_Wh_kg)+' Wh/kg')+
        '<p class="foot">This endpoint may coincide with breakdown. It excludes electrodes and packaging. '+
        '<a href="SOURCES.md#'+encodeURIComponent(p.source)+'">View evidence ↗</a></p>';
}
function refresh() {
    const key = $('case').value, spec=grid.cases[key];
    const n = counts.find(c=>c.scenario===key);
    $('counts').textContent=n.evaluated.toLocaleString('en-US')+' fitting stacks across all profiles';
    const visible = rows.filter(r=>r.scenario===key && ($('examples').checked || r.basis!=='exception'))
        .sort((a,b)=>b.Wh_kg-a.Wh_kg);
    $('summary').textContent = 'Up to '+spec.layers.toLocaleString('en-US')+' gaps, '+
        num(100*spec.fraction)+'% of the reference voltage and '+spec.cooling_g+' g of cooling hardware per cold cell.'+
        (spec.weibull?' Includes a hypothetical penalty for larger electrode area.':'')+
        (spec.max_V?' The terminal voltage is also limited to '+spec.max_V+' V.':'')+
        (spec.polymer_exponent?' Assumes a steeper decline in polymer energy at lower fields.':'');
    $('rank').replaceChildren();
    for(const r of visible) {
        const button = document.createElement('button');
        button.dataset.id = r.id;
        button.innerHTML = '<div class="rowTop"><span>'+text(films[r.id].material)+'</span><b>'+
            num(r.Wh_kg)+'</b></div><small>'+text(label(r))+
            (r.basis==='exception'?' · <span class="badge">exceptional report</span>':'')+'</small>'+
            '<div class="track"><i style="width:'+100*r.Wh_kg/visible[0].Wh_kg+'%"></i></div>';
        button.onclick = ()=>draw(r);
        $('rank').append(button);
    }
    $('rank').scrollTop=0;
    if (visible.length) draw(visible[0]);
    else {
        $('focus').textContent='No matching designs';
        $('detail').replaceChildren();
        $('context').replaceChildren();
    }
}
$('case').onchange=refresh;
$('examples').onchange=refresh;
refresh();
