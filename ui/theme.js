/* Paletas compartidas por la pantalla del tótem y el asistente. */
const PALETTES = {
  'fiesta-cosmica':      {bg:'#FFF8EB',surface:'#FFFFFF',text:'#292344',muted:'#6E6890',accent:'#6441C8',accent2:'#FFB548',err:'#B53345'},
  'expedicion-selva':    {bg:'#E8F5D9',surface:'#FFFFFF',text:'#183E2B',muted:'#5C7A66',accent:'#216442',accent2:'#F6C945',err:'#AD283D'},
  'submarino-electrico': {bg:'#071F3B',surface:'#123453',text:'#F0FAFF',muted:'#9FC2D6',accent:'#78E4F4',accent2:'#FF9472',err:'#FFADB7'},
  'taller-de-frutillas': {bg:'#FFE9EF',surface:'#FFF9FC',text:'#4A1932',muted:'#8A5B70',accent:'#AE2357',accent2:'#75D9D0',err:'#AC2925'},
  'sol-de-aventura':     {bg:'#FFF1A8',surface:'#FFFCED',text:'#382C21',muted:'#7A6647',accent:'#A34412',accent2:'#5364D9',err:'#AE2444'}
};
function applyPalette(name){
  const p = PALETTES[name] || PALETTES['fiesta-cosmica'];
  const r = document.documentElement.style;
  r.setProperty('--bg',p.bg); r.setProperty('--surface',p.surface); r.setProperty('--text',p.text);
  r.setProperty('--muted',p.muted); r.setProperty('--accent',p.accent);
  r.setProperty('--accent-2',p.accent2); r.setProperty('--err',p.err);
}
