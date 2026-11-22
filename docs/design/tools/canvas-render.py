"""Render an Obsidian .canvas like Obsidian does, screenshot it, and report layout problems."""
import json, sys, html, re, math
from playwright.sync_api import sync_playwright
canvas_path, out = sys.argv[1], sys.argv[2]
c = json.load(open(canvas_path))
COL = {"1":"#e93147","2":"#ec7500","3":"#e0ac00","4":"#08b94e","5":"#00bfbc","6":"#7852ee"}
def md(t):
    t = html.escape(t)
    t = re.sub(r"^## (.*)$", r"<h3>\1</h3>", t, flags=re.M)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"^- (.*)$", r"&bull; \1", t, flags=re.M)
    return t.replace("\n", "<br>")
nodes = c["nodes"]
minx = min(n["x"] for n in nodes)-60; miny = min(n["y"] for n in nodes)-60
maxx = max(n["x"]+n["width"] for n in nodes)+60; maxy = max(n["y"]+n["height"] for n in nodes)+60
W, H = maxx-minx, maxy-miny
parts = []
for n in sorted(nodes, key=lambda n: n["type"]!="group"):
    col = COL.get(n.get("color",""), "#888")
    x, y = n["x"]-minx, n["y"]-miny
    if n["type"]=="group":
        parts.append(f'<div class="g" style="left:{x}px;top:{y}px;width:{n["width"]}px;height:{n["height"]}px;border-color:{col};background:{col}14"><span class="gl">{html.escape(n.get("label",""))}</span></div>')
    else:
        parts.append(f'<div class="n" id="{n["id"]}" style="left:{x}px;top:{y}px;width:{n["width"]}px;height:{n["height"]}px;border-color:{col};background:{col}22"><div class="t">{md(n.get("text",""))}</div></div>')
page = f"""<html><head><style>
body{{margin:0;background:#1e1e1e;font-family:Inter,'Segoe UI',sans-serif;color:#dcddde}}
#w{{position:relative;width:{W}px;height:{H}px}}
.g{{position:absolute;border:2px solid;border-radius:10px;box-sizing:border-box}}
.gl{{position:absolute;top:-30px;left:0;font-size:20px;font-weight:600;color:#ccc}}
.n{{position:absolute;border:2px solid;border-radius:8px;box-sizing:border-box;overflow:hidden}}
.t{{padding:10px 14px;font-size:16px;line-height:1.45}}
.t h3{{margin:0 0 4px;font-size:19px}} code{{font-size:14px}}
svg{{position:absolute;left:0;top:0;overflow:visible}}
.lab{{position:absolute;transform:translate(-50%,-50%);background:#1e1e1e;color:#bbb;font-size:14px;padding:1px 6px;white-space:nowrap;border-radius:4px}}
</style></head><body><div id="w">{''.join(parts)}<svg id="s" width="{W}" height="{H}"></svg></div>
<script>
const edges={json.dumps(c.get("edges",[]))}, nodes={json.dumps(nodes)}, minx={minx}, miny={miny};
const byId=Object.fromEntries(nodes.map(n=>[n.id,n]));
function pt(n,side){{const x=n.x-minx,y=n.y-miny,w=n.width,h=n.height;
 return {{top:[x+w/2,y,0,-1],bottom:[x+w/2,y+h,0,1],left:[x,y+h/2,-1,0],right:[x+w,y+h/2,1,0]}}[side];}}
const s=document.getElementById('s'); let svg='<defs><marker id="a" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#999"/></marker></defs>';
const report=[]; const labels=[];
function bez(p0,p1,p2,p3,t){{const u=1-t;return [u*u*u*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t*t*t*p3[0],u*u*u*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t*t*t*p3[1]];}}
for(const e of edges){{const a=byId[e.fromNode],b=byId[e.toNode];
 const fs=e.fromSide||'right', ts=e.toSide||'left';
 const A=pt(a,fs),B=pt(b,ts); const d=Math.hypot(B[0]-A[0],B[1]-A[1]); const o=Math.min(Math.max(d*0.4,40),250);
 const c1=[A[0]+A[2]*o,A[1]+A[3]*o], c2=[B[0]+B[2]*o,B[1]+B[3]*o];
 svg+=`<path d="M${{A[0]}},${{A[1]}} C${{c1[0]}},${{c1[1]}} ${{c2[0]}},${{c2[1]}} ${{B[0]}},${{B[1]}}" stroke="#999" stroke-width="2.5" fill="none" marker-end="url(#a)"/>`;
 // crossing check
 for(const n of nodes){{ if(n.type==='group'||n.id===a.id||n.id===b.id) continue;
   const x=n.x-minx,y=n.y-miny; let hit=false;
   for(let i=1;i<40;i++){{const p=bez(A,c1,c2,B,i/40); if(p[0]>x+2&&p[0]<x+n.width-2&&p[1]>y+2&&p[1]<y+n.height-2){{hit=true;break;}}}}
   if(hit) report.push(`EDGE ${{e.fromNode}}->${{e.toNode}} crosses card ${{n.id}}`);}}
 // backwards check: does the curve leave its source going into own card
 if(e.label){{const m=bez(A,c1,c2,B,0.5); labels.push([e,m]);}}
}}
s.innerHTML=svg;
const w=document.getElementById('w');
for(const [e,m] of labels){{const l=document.createElement('div');l.className='lab';l.textContent=e.label;l.style.left=m[0]+'px';l.style.top=m[1]+'px';l.dataset.e=e.fromNode+'->'+e.toNode;w.appendChild(l);}}
const labs=[...document.querySelectorAll('.lab')].map(l=>[l,l.getBoundingClientRect()]);
for(let i=0;i<labs.length;i++)for(let j=i+1;j<labs.length;j++){{const r=labs[i][1],q=labs[j][1];
 if(r.left<q.right&&q.left<r.right&&r.top<q.bottom&&q.top<r.bottom) report.push('LABEL overlap '+labs[i][0].dataset.e+' / '+labs[j][0].dataset.e);}}
for(const [l,r] of labs) for(const n of document.querySelectorAll('.n')){{const q=n.getBoundingClientRect();
 if(r.left<q.right&&q.left<r.right&&r.top<q.bottom&&q.top<r.bottom) report.push('LABEL '+l.dataset.e+' over card '+n.id);}}
for(const n of document.querySelectorAll('.n')){{const t=n.firstChild; if(t.scrollHeight>n.clientHeight+1) report.push('OVERFLOW '+n.id+' needs '+(t.scrollHeight+4)+'px');}}
const gs=nodes.filter(n=>n.type==='group');
for(const n of nodes){{ if(n.type==='group')continue; const inside=gs.filter(g=>n.x>=g.x&&n.y>=g.y&&n.x+n.width<=g.x+g.width&&n.y+n.height<=g.y+g.height);
  const partial=gs.filter(g=>!inside.includes(g)&&n.x<g.x+g.width&&g.x<n.x+n.width&&n.y<g.y+g.height&&g.y<n.y+n.height); if(partial.length) report.push('CARD '+n.id+' straddles group '+partial.map(g=>g.id));}}
const cards=nodes.filter(n=>n.type!=='group');
for(let i=0;i<cards.length;i++)for(let j=i+1;j<cards.length;j++){{const p=cards[i],q=cards[j];
 if(p.x<q.x+q.width&&q.x<p.x+p.width&&p.y<q.y+q.height&&q.y<p.y+p.height) report.push('CARD overlap '+p.id+' / '+q.id);}}
window.REPORT=report;
</script></body></html>"""
open(out.replace(".png",".html"),"w").write(page)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width":int(W),"height":int(H)})
    pg.goto("file://"+out.replace(".png",".html")); pg.wait_for_timeout(300)
    print("\n".join(pg.evaluate("window.REPORT")) or "NO PROBLEMS")
    pg.screenshot(path=out, full_page=True); b.close()
print(f"size {W}x{H}")
