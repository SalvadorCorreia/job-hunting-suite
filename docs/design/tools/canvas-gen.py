"""Generate the suite architecture canvas: one lane per workflow, cards left to right."""
import json, sys, html, re
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]
CW, GAP, PAD, LANE_GAP, ROW_GAP = 290, 90, 40, 110, 70
OWN = {"suite":"5","upfirst":"5","career-ops":"4","plugin":"3","trial":"2","vault":"6","hidden":"6","private":"1","outside":None,"you":None,"rule":"1"}
TAG = {"suite":"suite code","upfirst":"suite for now, offered upstream","career-ops":"career-ops","plugin":"career-ops plugin","trial":"trial: adopt or drop",
       "vault":"vault note","hidden":"vault, hidden folder","private":"vault, read by code only","outside":"outside service","you":"you","rule":"private data, rule or decision"}
def card(id, owner, title, body, col, row=0, span=1):
    return dict(id=id, owner=owner, text=f"**{title}**\n`{TAG[owner]}`\n{body}".rstrip(), col=col, row=row, span=span)
lanes = [
 ("legend", "Key: colour and tag say who owns each part", [
   card("k_suite","suite","Suite code","our own code; tagged 'offered upstream' when career-ops gets it first",0),
   card("k_co","career-ops","career-ops","upstream core, a pinned submodule",1),
   card("k_plug","plugin","career-ops plugin","installed through career-ops",2),
   card("k_trial","trial","Trial","candidate tried in M1-M6, then adopted or dropped",3),
   card("k_vault","vault","Vault note","optional: what you read and edit in Obsidian",4),
   card("k_priv","rule","Red: private, or a rule","data no model reads; also rules and open points",5),
   card("k_out","outside","Outside, or you","grey: a service we connect to, or a step you take",6),
 ], []),
 ("l1", "1. Profile: in your vault if you use one (optional), at the privacy level you choose", [
   card("p_you","you","You","answer interviews, hand over CVs, confirm facts",0),
   card("p_sk","suite","Profile skills","onboard (vault if wanted, and the career-ops data folder), profile-import, profile-interview, values-interview",1),
   card("p_prof","vault","Profile, Skills, Projects, Scoring","facts with verified and cv_visibility (hide / ask)",2),
   card("p_met","suite","Metrics refresh","live project numbers, rounded down",3),
   card("p_exp","suite","Bridge: export","hide never leaves the vault; ask only after your OK. Upstream: C3",4),
   card("p_co","hidden",".career-ops profile files","cv.md, config/profile.yml, career-profile.yml",5),
   card("p_priv","rule","Privacy level","chosen when the profile is created: what no model may read (name, contacts, repo links...). Same-length placeholders at import, export, CV and forms; real values return after the last model step. MVP: the owner's level",1,1,2),
   card("p_novault","career-ops","Without a vault","the profile lives in career-ops' own files; vault export and render are off",3,1,2),
 ], [("p_you","p_sk","answers"),("p_sk","p_prof","writes"),("p_prof","p_met",None),("p_met","p_exp","fresh facts"),("p_exp","p_co","export")]),
 ("l2", "2. Find and judge: daily, started by the suite timer", [
   card("f_boards","outside","Job boards, ATS APIs","",0),
   card("f_alerts","outside","Job alert emails","Gmail Job Alerts label",0,1),
   card("f_scan","career-ops","Scan","dedupe, liveness, certain filters. Upstream: C1 Portuguese and EU sources",1),
   card("f_ingest","plugin","Alert ingest","bundled gmail plugin or linkedin-alerts; the suite's research-add until one is adopted",1,1),
   card("f_eval","career-ops","Triage and evaluate","two passes; posting text handled as untrusted; salary benchmarks; the model sees the posting and only the facts it needs",2),
   card("f_score","upfirst","Per-criterion scorer","your criteria rated with quotes; score.py adds up; unknowns become questions. Upstream: C5",3),
   card("f_comp","upfirst","Company signals","legal entity, status, funding, company type. Upstream: C12",4),
   card("f_rend","suite","Bridge: render","career-ops files into schema notes; vault mode only",5),
   card("f_notes","vault","Positions, Companies, digest","read each morning; old notes kept read-only",6),
 ], [("f_boards","f_scan","postings"),("f_alerts","f_ingest","emails"),("f_ingest","f_scan","leads","top","bottom"),
     ("f_scan","f_eval",None),("f_eval","f_score","reports"),("f_score","f_comp",None),("f_comp","f_rend",None),("f_rend","f_notes",None)]),
 ("l3", "3. Apply: you choose, code does the forms", [
   card("a_you","you","You","pick positions, or approve a batch the suite suggests",0),
   card("a_cv","career-ops","Tailored CV","latex mode with our one-page ats template; fact gate; ATS check. Upstream: C4 page fill",1),
   card("a_aa","suite","Auto-apply","modes: review each (default: you check the filled form and press Submit), batch, unattended (off by default). Your rules, protected companies, CV confidence minimum. Runs career-ops checks first: live link, duplicate, blacklist",2),
   card("a_id","private","Identity record","name, contacts, standing answers, never-fill choices",2,1),
   card("a_trial","trial","FormFilla, prepare-application","field matching and ATS detection to reuse",2,-1),
   card("a_out","career-ops","Letters and outreach","optional per application: cover letters, application emails, referral asks (cover, email, contacto)",1,1),
   card("a_ats","outside","Application form","Greenhouse, Lever, Ashby...; on a captcha or unknown question, pause and ask you",3),
   card("a_trk","career-ops","Tracker","status Applied (set-status); answers saved to the report",4),
 ], [("a_you","a_cv",None),("a_cv","a_aa","CV PDF"),("a_id","a_aa","code only","top","bottom"),("a_trial","a_aa","reused","bottom","top"),
     ("a_aa","a_ats","fill, submit"),("a_ats","a_trk","after submit")]),
 ("l4", "4. Track replies: daily, started by the suite timer", [
   card("t_mail","outside","Automation mailbox","+jobs mail and your forwards",0),
   card("t_is","suite","inbox-sync","reader with no write tools, checker, actor; labels and undo. Upstream: C2",1),
   card("t_rep","suite","Daily report, ntfy","phone alert with counts only",1,1),
   card("t_phone","you","Your phone","read the report; reply with Gmail labels",2,1),
   card("t_rc","hidden","reply-candidates.json","proposals from inbox-sync",2),
   card("t_rw","career-ops","reply-watch, tracker","you confirm each proposal; follow-up cadence",3),
   card("t_rend","suite","Bridge: render","vault mode only",4),
   card("t_apps","vault","Applications","rewritten from the tracker, never edited by hand",5),
 ], [("t_mail","t_is","read only"),("t_is","t_rep",None,"bottom","top"),("t_rep","t_phone","counts"),("t_is","t_rc","proposals"),
     ("t_rc","t_rw",None),("t_rw","t_rend",None),("t_rend","t_apps",None)]),
 ("l5", "5. Prepare for interviews", [
   card("i_trk","career-ops","Tracker","a process reaches interview",0),
   card("i_prep","career-ops","Interview prep","brief per company, plan, AI mock, story bank, debrief, invites",1),
   card("i_sloth","trial","slothprep","coding drills and spaced review tied to the target job. Upstream: C8",1,1),
   card("i_host","outside","Hosted practice","human mocks: interviewing.io, Exponent; NeetCode, Grind 75",0,1),
   card("i_rend","suite","Bridge: render","vault mode only",2),
   card("i_notes","vault","Interviews","prep and debriefs as notes",3),
 ], [("i_trk","i_prep",None),("i_prep","i_sloth","session files","bottom","top"),("i_prep","i_rend",None),("i_rend","i_notes",None)]),
 ("l6", "6. Review and learn: weekly", [
   card("r_trk","career-ops","Tracker, status log","",0),
   card("r_dec","upfirst","Learning from decisions","decisions.py: from what you applied to, discarded and interviewed for, suggests weight and filter changes; never edits Scoring.md. Upstream: C13",1),
   card("r_cal","career-ops","calibrate, retro, patterns","score bands against outcomes",1,1),
   card("r_week","vault","Weekly plan and review","template now; C7 plugin with calendar later; C10 broaden with adjacent roles (career-ops titles); C11 excitement",2),
 ], [("r_trk","r_dec",None),("r_trk","r_cal",None),("r_dec","r_week","suggestions"),("r_cal","r_week",None)]),
 ("l7", "7. Where it lives, and the rules around it", [
   card("w_suite","suite","job-hunting-suite repo","own code: bridge, profile skills, scorer, company signals, auto-apply, inbox-sync, timers, docs, tests",0),
   card("w_sub","career-ops","Submodules","career-ops at a pinned upstream version; adopted trials join later",1),
   card("w_plug","plugin","Plugins","installed by career-ops' own plugin registry, not as submodules",2),
   card("w_ci","suite","CI","tries each submodule update offline: install, contract tests, end to end on a fake vault with simulated positions, personal-data check. A failure keeps the pin and opens an issue, then the suite is fixed to run on the newest version; new upstream features are adopted",3),
   card("w_priv","rule","Privacy rule","model providers see only what code builds for the task, at the privacy level the user chose; hide facts never leave the vault",4),
   card("w_fork","outside","Your GitHub forks","only to send PRs upstream (C1-C11)",5),
   card("w_friends","outside","Friends","setup guide, career-ops Cowork plugin, hosted tools (Welcome to the Jungle, CDDQ, O*NET)",6),
   card("w_use","you","How you use it","Obsidian to read and edit the vault; any agent CLI (Claude Code, Codex, Gemini CLI) to run skills; the career-ops web UI or dashboard; your phone for alerts",0,1,2),
   card("w_open","rule","Decided in review, 2026-11-22","1. The vault is optional. 2. Privacy levels chosen per user; the MVP follows the owner, later levels must stay possible. 3. Scorer, company signals and learning from decisions go upstream first; kept only if rejected for good reasons. 4. Alert emails: keep research-add for now",2,1,3),
 ], []),
]
def md(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t); t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t.replace("\n","<br>")
cards = [c for _,_,cs,_ in lanes for c in cs]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page()
    pg.set_content("<style>body{font-family:Inter,'Segoe UI',sans-serif}div{box-sizing:border-box;padding:10px 14px;font-size:16px;line-height:1.5}code{font-size:14px}</style>" +
        "".join(f'<div id="{c["id"]}" style="width:{CW*c["span"]+GAP*(c["span"]-1)}px">{md(c["text"])}</div>' for c in cards))
    hs = {c["id"]: pg.evaluate(f"document.getElementById('{c['id']}').scrollHeight") + 34 for c in cards}
    b.close()
nodes, edges, y = [], [], 0
for lid, label, cs, es in lanes:
    rows = sorted({c["row"] for c in cs}); rh = {r: max(hs[c["id"]] for c in cs if c["row"]==r) for r in rows}
    ncol = max(c["col"]+c["span"] for c in cs)
    top = y + PAD
    rowy = {}; cur = top
    for r in rows: rowy[r] = cur; cur += rh[r] + ROW_GAP
    lane_h = cur - ROW_GAP + PAD - y
    nodes.append(dict(id=lid, type="group", label=label, x=0, y=y, width=PAD*2+ncol*CW+(ncol-1)*GAP, height=lane_h))
    for c in cs:
        n = dict(id=c["id"], type="text", text=c["text"], x=PAD+c["col"]*(CW+GAP), y=rowy[c["row"]], width=CW*c["span"]+GAP*(c["span"]-1), height=rh[c["row"]])
        if OWN[c["owner"]]: n["color"] = OWN[c["owner"]]
        nodes.append(n)
    for e in es:
        a, bb, lab = e[0], e[1], e[2]; fs = e[3] if len(e)>3 else "right"; ts = e[4] if len(e)>4 else "left"
        d = dict(id=f"{a}--{bb}", fromNode=a, fromSide=fs, toNode=bb, toSide=ts, toEnd="arrow")
        if lab: d["label"] = lab
        edges.append(d)
    y += lane_h + LANE_GAP
json.dump({"nodes":nodes,"edges":edges}, open(OUT,"w"), indent="\t")
print("written", len(nodes), "nodes", len(edges), "edges")
