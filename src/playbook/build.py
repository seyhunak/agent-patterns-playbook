"""Builds build/playbook.html, which render.js prints to PDF. Run from the repo root."""
import html, json, math, os, re, sys
sys.path.insert(0,'src/example'); sys.dont_write_bytecode=True
import compare_patterns as cp
INK,MUT,LINE,SOFT='#141a26','#566072','#d5dae3','#f2f4f8'
AG,HU='#0b5563','#e8590c'; AGS,HUS='#e2f0f3','#fdeadf'; S1,S2='#a3adbd','#2f3a4f'

def fo(x,y,w,h,t,cls=''):
    return f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}"><div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}" style="height:{h}px"><span>{t}</span></div></foreignObject>'
def box(x,y,w,h,t,fill,stroke,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'+fo(x+5,y+2,w-10,h-4,t,cls)
def tx(x,y,t,a='start',s=11.5,f=INK,w=400): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" fill="{f}" font-weight="{w}">{t}</text>'
def ln(x1,y1,x2,y2,c=MUT,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def path(d,c=MUT,w=1.4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def dia(x,y,r,f=HU,t=''): return f'<path d="M{x} {y-r}L{x+r} {y}L{x} {y+r}L{x-r} {y}Z" fill="{f}"/>'+(tx(x,y+4,t,'middle',11,'#fff',700) if t else '')
DEFS=f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="{MUT}"/></marker></defs>'
def svg(h,c,label,w=674): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">{DEFS}{c}</svg>'
def fig(title,s,cap=''): return f'<figure><figcaption class="ft">{title}</figcaption>{s}'+(f'<div class="cap">{cap}</div>' if cap else '')+'</figure>'
def bar(x,y,w,h,f):
    r=min(4,w/2); return f'<path d="M{x} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x}Z" fill="{f}"/>'
def table(head,rows,widths,cls=''):
    c=''.join(f'<col style="width:{w}%">' for w in widths)
    o=f'<table class="{cls}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in head)+'</tr></thead><tbody>'
    for r in rows: o+=f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>'
    return o+'</tbody></table>'
P=[]
def page(body,sec=''):
    n=len(P)+1
    P.append(f'<section class="page"><div class="body">{body}</div><footer><span>Agent patterns playbook</span><span>{sec}</span><span>{n}</span></footer></section>')
def h1(i,t): return f'<h1 id="s{i}">{i}. {t}</h1>'
load=lambda f: json.load(open(f,encoding='utf-8'))
A=load('src/content/patterns.json')
sup=lambda t: re.sub(r'\{([\d,]+)\}',r'<sup>\1</sup>',t)
STYLE={'q':(SOFT,'#b9c1ce',''),'p':('#fff',S1,''),'m':('#fff',INK,''),'r':(AGS,AG,''),'d':(HUS,HU,''),'s':(AG,AG,'w'),'a':(S2,S2,'w b')}
def diagram(a):
    """Draws the nodes and edges that the slide deck also uses."""
    s=''
    for X,y,w,h,k,t in a['nodes']:
        if k=='g': s+=f'<rect x="{X}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{S1}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    for e in a['edges']:
        pts=e if not isinstance(e[-1],str) else e[:-1]
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        s+=path(d).replace('/>',' marker-start="url(#a)"/>') if isinstance(e[-1],str) else path(d)
    for X,y,w,h,k,t in a['nodes']:
        if k!='g': f,st,c=STYLE[k]; s+=box(X,y,w,h,t,f,st,c)
    for x,y,t in a['labels']: s+=tx(x,y,t,s=12,f=MUT)
    return svg(a['h'],s,a['name']+': '+a['tag']+'. '+' '.join(a['how']))
def num(v,u,whole=False,dp=1): return (f'{v:.0f}' if whole else f'{v:.{dp}f}')+u
def chart(c,left=214,width=370):
    S=c['series']; two=len(S)>1; bh=11 if two else 17; gap=(len(S)*bh+9) if two else 25; dp=c.get('dp',1); wh=all(float(v).is_integer() for r in c['values'] for v in r)
    s=''; y=0; k=width/c['max']
    if two:
        for i,n in enumerate(S): s+=f'<rect x="{left+i*190}" y="0" width="11" height="11" rx="2" fill="{[S1,AG][i]}"/>'+tx(left+17+i*190,10,n,s=12)
        y=22
    y0=y
    for j,l in enumerate(c['labels']):
        s+=tx(left-10,y+(len(S)*bh)/2+4,l,'end',12.3)
        for i in range(len(S)):
            v=c['values'][i][j]; f=[S1,AG][i] if two else (AG if j in c['hi'] else S1); yy=y+i*(bh+1)
            s+=bar(left,yy,v*k,bh,f)+tx(left+v*k+7,yy+bh-1.5 if two else yy+13,num(v,c['unit'],wh,dp),w=700,s=11.4 if two else 11.8)
        y+=gap
    s+=f'<line x1="{left}" y1="{y0-3}" x2="{left}" y2="{y-6}" stroke="{MUT}"/>'
    return svg(y-4,s,c['title']+'. '+' '.join(f"{l}: "+', '.join(f'{n} {num(c["values"][i][j],c["unit"],wh,dp)}' for i,n in enumerate(S))+'.' for j,l in enumerate(c['labels'])))
def pseudo(L): return '<pre class="code">'+re.sub(r'(#.*)',r'<i>\1</i>',html.escape('\n'.join(L),quote=False))+'</pre>'
ul=lambda L: '<ul>'+''.join(f'<li>{t}</li>' for t in L)+'</ul>'
KEY='<div class="key wrap">'+''.join(f'<span><i style="background:{f};border:1.3px solid {s}"></i>{t}</span>' for f,s,t in [('#fff',INK,'An AI model'),('#fff',S1,'Ordinary code'),(HUS,HU,'A person decides'),(AGS,AG,'Rules and evidence')])+'</div>'
GROUPS=[('Can one call do it?','Always try this first',[1]),('Do you know the path?','Then let code run it',[2,3,4]),('Can something test it?','Then try again',[5]),('Is the path unknown?','Then let a model pick',[6,7,8,9])]
LAD=[('Fixed path','Code runs the same steps (1, 2, 4)','p'),('One turn','A model picks a branch (3)','p'),('Until it passes','A test decides when to stop (5)','p'),('Every step','A model picks what comes next (6, 7)','m'),('Other agents','A model decides who does what (8, 9)','m')]

# ---------- 1 cover: the nine diagrams, drawn small
W='#fff'; fnt='style="font-family:Archivo"'
s=''
for i,a in enumerate(A):
    k=.292; ox=60+i%3*238; oy=470+i//3*176; dy=(118-a['h']*k)/2
    g=''
    for e in a['edges']: g+='<path d="M'+'L'.join(f'{x} {y}' for x,y in e)+f'" fill="none" stroke="{W}" stroke-width="5"/>'
    for X,y,w,h,t,_ in a['nodes']:
        f=HU if t=='d' else W if t in 'ra' else AG
        g+=f'<rect x="{X}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{HU if t=="d" else W}" stroke-width="7"/>'
    s+=f'<g transform="translate({ox} {oy+dy:.1f}) scale({k})">{g}</g><text x="{ox}" y="{oy+138}" font-size="15" font-weight="600" fill="{W}" {fnt}>{a["n"]}. {a["name"]}</text>'
P.append(f"""<section class="page cover"><svg viewBox="0 0 794 1123" width="794" height="1123" aria-hidden="true">{s}</svg>
<div class="ct"><h1>The agent<br>patterns<br>playbook</h1><p>Nine ways to arrange AI models, code and people, and how each one fails</p></div>
<div class="cb"><span><i class="d"></i>A person decides</span><span class="r">December 2026</span></div></section>""")

# ---------- 2 summary
DATA=load('src/example/designs.json'); RES={r['name']:r for r in cp.compare(DATA)}; k1=lambda d,k: round(1000*RES[d][k])
ONE,CH,VO,CK,LO,MA,MC=RES
assert round(100*.95**5)==77 and [k1(d,'wrong') for d in RES]==[200,226,135,65,265,302,86] and [k1(d,'cost') for d in RES]==[37,57,171,60,242,121,128]
toc=[('Start here',[('who','Who decides the next step?',3),('map','Find your pattern',4)]),('The nine patterns',[(f's{a["n"]}',f'{a["n"]}. {a["name"]}',4+a['n']) for a in A]),('Combine and run',[('side','All nine compared',14),('one','One agent or several?',15),('join','Put patterns together',16),('math','The arithmetic of steps',17),('ex','Compare designs before you build',18),('plan','Climb one step at a time',19),('ck','Checklist',20),('src','Sources',21)])]
page(f"""<h1 class="plain">The short version</h1>
<p class="lead">Five steps, each right 95% of the time. That sounds safe. But if every step must be right, the whole job works only 77% of the time.</p>
<p>That is why the shape of an AI system matters as much as the model in it. Every step you add can help, and every step can also go wrong. This playbook covers nine ways to arrange AI models, code and people, what each one is good for, how it fails, and how to compare designs before you build them.</p>
<h2>Five rules</h2>
<ol class="rules">
<li><b>Start with one good call.</b> Add a step only when a test shows that you need it.</li>
<li><b>If you know the steps, let code run them.</b> A model that picks an order you already know adds cost and mistakes.</li>
<li><b>Add checks before you add agents.</b> A check that notices errors often does more than another opinion.</li>
<li><b>Put limits in code.</b> Steps, minutes, money and rights are not suggestions.</li>
<li><b>Split work only where it really splits.</b> Everything that changes hands can get lost.</li></ol>
<div class="two"><div><h2>Who this is for</h2><p>People who design or approve AI systems: engineers, architects, product leads and the people who pay for them.</p><h2>How to use it</h2><p>Start with the question on <a href="#who">page 3</a>. Each pattern then has one page with a diagram, pseudocode, evidence and common failures. <a href="#ex">Page 18</a> has a program that compares designs with your own numbers.</p>
<h2>How to read the diagrams</h2>{KEY}<p class="small">Orange marks a decision by a person.</p></div>
<nav class="tight">"""+''.join(f'<h2>{g}</h2>'+''.join(f'<a href="#{i}"><span>{t}</span><span>{p}</span></a>' for i,t,p in L) for g,L in toc)+'</nav></div>','Summary')

# ---------- 3 who decides
s=''
for i,(t,b,k) in enumerate(LAD):
    X=i*137; y=88-i*22; f_,st,c=STYLE[k]; s+=box(X,y,126,84,f'<b>{t}</b><br>{b}',f_,st,'s')
    if i<4: s+=path(f'M{X+126} {y+24}H{X+131}V{y+10}H{X+137}')
page(f"""<h1 id="who">Who decides the next step?</h1>
<p class="lead">All nine patterns are answers to this one question. The more a model decides, the more kinds of work it can handle, and the harder it is to predict, test and pay for.</p>
{fig('From “code decides” to “a model directs other models”',svg(176,s,'Five levels: code runs a fixed path, a model picks a branch, a test decides when to stop, a model picks every step, a model directs other models.'),'The numbers are the patterns. Move right only when the work forces you to.')}
{table(['What the model decides','Patterns','What you give up'],[
['Nothing about the path','One call (1), chain (2), side by side (4)','Very little. You can test each step alone'],
['One turn','Router (3)','You must test the choice as well'],
['When it is good enough','Draft and test (5), with a real test','A fixed cost, unless you limit the tries'],
['Every step','Tool loop (6), plan first (7)','A known path. Two runs can differ'],
['Who does what','Manager (8), handover (9)','A clear owner, unless you store it in code']],[27,38,35])}
<h2>A simple test</h2>
<p>Write the steps for ten real cases on paper. Then compare the lists:</p>
<ul><li><b>All ten are the same.</b> Use a chain. You have just written it.</li>
<li><b>There are three or four kinds.</b> Use a router with a chain for each.</li>
<li><b>Every list is different.</b> A tool loop may be right. Ask first whether these cases should be automated at all.</li></ul>
<h2>What “agent” means here</h2>
<p>People use the word for everything from one prompt to a team of programs. In this playbook, an agent is a model that picks its own next step (6 to 9). Everything else is a workflow, where code picks the step (1 to 5, with one small choice in 3). A similar line is drawn in a widely read guide by an AI vendor.<sup>11</sup> Most useful systems are workflows, and that is nothing to be ashamed of.</p>
<div class="call"><b>Freedom has a price.</b> If the model may pick any step, you have to test every step it might pick, including the ones you did not think of.</div>""",'Who decides?')

# ---------- 4 map
s=''
for i,(q,b,L) in enumerate(GROUPS):
    X=i*172; s+=f'<rect x="{X}" y="4" width="158" height="52" rx="5" fill="{AG}"/>'+fo(X+4,6,150,48,f'<b>{q}</b><br>{b}','w s')+(ln(X+158,30,X+172,30) if i<3 else '')
    for j,n in enumerate(L): s+=box(X+4,66+j*37,150,31,f'{n}. {A[n-1]["name"]}',*STYLE['p'])
page(f"""<h1 id="map">Find your pattern</h1>
<p class="lead">Ask these four questions in order, and stop at the first pattern that passes your test. Most work never gets to the last column.</p>
{fig('Four questions, nine patterns',svg(210,s,'Can one call do it: one call. Do you know the path: fixed chain, router, side by side. Can something test it: draft and test. Is the path unknown: tool loop, plan first, manager and workers, handover.'))}
<h2>Start from what you hear</h2>
{table(['What people say','Look at','What to ask'],[
['“We need an agent for this”','1. One call','What does one good request get right?'],
['“It should follow our process”','2. Fixed chain','Who has written the process down?'],
['“Every request is different”','3. Router','Different in how many ways?'],
['“It takes too long”','4. Side by side','Which parts do not need each other?'],
['“Let it check its own work”','5. Draft and test','What can tell right from wrong, apart from the model?'],
['“It should figure it out”','6. Tool loop','What may it do, and when must it stop?'],
['“It started doing things”','7. Plan first','Who sees the plan before it runs?'],
['“Let’s give it a team”','8. Manager and workers','Which parts are truly separate?'],
['“Customers have to repeat it”','9. Handover','What is in the note, and who owns the case?']],[32,26,42])}
<h2>If you can only remember three</h2>
<ul><li><b>One call (1),</b> because you need it to know whether anything else is better.</li>
<li><b>Fixed chain (2),</b> because most business processes already are one.</li>
<li><b>Tool loop (6),</b> because it is the right answer when the path is really unknown.</li></ul>
<p class="small">The names differ from source to source. “Side by side” is also called parallelization, “draft and test” evaluator and optimizer, “manager and workers” orchestrator and workers, and “handover” handoff.</p>""",'Find your pattern')

# ---------- 5 to 13, one page each
for a in A:
    page(f"""<div class="arch"><div class="kick">{a['where']}</div>"""+h1(a['n'],a['name'])+f"""
<p class="lead">{a['lead']}</p>
{fig(a['tag'],diagram(a))}
<div class="two wide"><div><h2>How it works</h2><ol>{''.join(f'<li>{t}</li>' for t in a['how'])}</ol></div>
<div><h2>Use it when</h2>{ul(a['use'])}<h2>Be careful when</h2>{ul(a['avoid'])}</div></div>
{pseudo(a['code'])}
{fig(a['chart']['title'],chart(a['chart']),sup(a['chartsrc']))}
<p>{sup(a['evidence'])}</p>
{table(['How it fails','What to do'],a['fail'],[38,62])}</div>""",a['name'])

# ---------- 14 side by side
page(f"""<h1 id="side">All nine compared</h1>
<p class="lead">Cost, waiting time and surprises all tend to grow as you go down this table. So does the range of work a pattern can handle.</p>
{table(['Pattern','Who decides','Cost','Speed','Best for','How it usually fails'],[[f"{a['n']}. {a['name']}",a['decides'],a['cost'],a['speed'],a['best'],a['weak']] for a in A],[18,16,17,16,17,16],'cmp')}
<p class="small">Typical cases, judged by this playbook. Not measurements.</p>
<h2>What to test in each group</h2>
{table(['Patterns','Test this first','A sign of trouble'],[
['One call, chain (1, 2)','Each step alone, then the whole path','Every step passes, and the result is still wrong'],
['Router (3)','The choice, type by type','“Unclear” is never used, or used for everything'],
['Votes and tries (4, 5)','How often they change the answer','They never do'],
['Tool loop, plan first (6, 7)','The same case, eight times','Different results for the same case'],
['Manager, handover (8, 9)','What gets lost between agents','Agents repeat work, or nobody owns the case']],[30,34,36])}
<h2>Pairs that only look safe</h2>
{table(['Pair','Why to be careful'],[
['Two agents with the same model','They tend to share the same blind spots. A different method checks better.'],
['A reviewer agent and no measured catch rate','Plant ten known errors. If it finds three, you know what it is worth.'],
['A good demo and one run per test','A single run hides how often the result changes.']],[38,62])}""",'All nine compared')

# ---------- 15 one or several
page(f"""<h1 id="one">One agent or several?</h1>
<p class="lead">Teams of agents look like teams of people, and that makes them easy to draw. The useful question is a different one: what do you gain that one agent with good tools does not give you?</p>
<h2 class="first">Three good reasons</h2>
{table(['Reason','Example','Pattern'],[
['The parts are separate, and there is too much to read for one agent','Compare forty suppliers from public sources','Manager and workers (8)'],
['The rights must be separate','One agent reads emails from outside, another may change records','Chain (2), with a form between them'],
['The topics are separate, and each needs its own rules','Billing questions and technical faults','Router (3) or handover (9)']],[38,38,24])}
<h2>Four weak reasons</h2>
<ul><li><b>“It mirrors our departments.”</b> Departments exist because people have limited time and knowledge. A model can read all the rules at once.</li>
<li><b>“A second agent will check the first.”</b> Only if it has something the first one did not: a test, a source, a different method.</li>
<li><b>“Each agent stays simple.”</b> The agents do. The messages between them do not.</li>
<li><b>“It scales.”</b> Many cases at once is a matter of running copies, not of splitting one case.</li></ul>
<h2>What the numbers say</h2>
<p>A study of 260 setups kept the tools and the token budget equal.<sup>8</sup> Compared with one agent, a team did up to 81% better on finance questions that split well, and up to 70% worse on step-by-step planning. Once one agent solved more than about 45% of the tasks, adding agents tended to make things worse. Teams without a central check also spread mistakes more.</p>
<p>These are averages over test tasks. They do not decide your case, but they do tell you what to try first.</p>
<h2>Ask these before you add an agent</h2>
<ol><li>What does one agent with the same tools and the same budget achieve?</li>
<li>Can the parts be done in any order, by people who never talk to each other?</li>
<li>What exactly is passed on, and what happens if a detail is missing?</li>
<li>Who owns the result when two agents disagree?</li>
<li>How would you find out which agent made the mistake?</li></ol>
<div class="call"><b>Fair comparison.</b> A team of five agents that uses five times the tokens should be compared with one agent that may also use five times the tokens, for example by voting (4).</div>
<p class="small">The reasons and questions are this playbook’s recommendations.</p>""",'One agent or several?')

# ---------- 16 combine
nodes=[(0,'New case','q'),(1,'Router (3)','m'),(2,'Chain with checks (2)','p'),(3,'Draft and test the reply (5)','p'),(4,'Sent','a')]
s=''
for i,t,k in nodes:
    X=i*138; f_,st,c=STYLE[k]; s+=box(X,0,122,48,t,f_,st,c or 's')+(ln(X+122,24,X+138,24) if i<4 else '')
s+=box(138,86,122,48,'Unclear: a person',HUS,HU,'s')+path('M199 48V86')+box(276,86,122,48,'Contract search: tool loop (6)','#fff',INK,'s')+path('M326 48V86')+path('M348 86V48')+box(414,86,122,48,'Large sum: a person approves',HUS,HU,'s')+path('M475 48V86')+path('M536 110H613V48')
page(f"""<h1 id="join">Put patterns together</h1>
<p class="lead">Real systems mix patterns. The safest mix is a fixed path on the outside, with freedom only in the one step that needs it.</p>
{fig('Example: answering a supplier’s claim',svg(138,s,'New case, router, chain with checks, draft and test the reply, sent. Unclear cases go to a person. The chain calls a tool loop to search contracts. Large sums need a person’s approval.'),'Only the contract search is free to choose its steps, and it can only read.')}
<h2>Three rules for mixing</h2>
<ul><li><b>Code outside, model inside.</b> The outer path decides what happens to money and customers. A loop inside it returns a form that code can check.</li>
<li><b>Limit each part, not only the whole.</b> Give the inner loop its own steps, minutes and budget.</li>
<li><b>One level of freedom at a time.</b> A manager whose workers are managers is very hard to test.</li></ul>
<h2>Common mixes</h2>
{table(['Mix','Good for','Watch out for'],[
['Router, then a chain per type','Inboxes, claims, service requests','Types that share most of their steps'],
['Chain with one tool loop inside','Casework with one open question','The loop returning prose, not a form'],
['Plan first, then side by side','Research and large reviews','Parts that turn out to depend on each other'],
['Tool loop with a test at the end','Code changes, data fixes','The agent changing the test itself']],[32,34,34])}
<h2>Rights follow the pattern</h2>
<p>The more a model decides, the less it should be allowed to change. An agent that reads text from outside can be tricked by that text. Do not give one agent private data, outside text and a way to send things out, all at the same time. The <a href="https://github.com/seyhunak/agent-security-playbook">agent security playbook</a> explains how to separate them.</p>
<h2>Write it down on one page</h2>
<p>For each step: who does it (code, model or person), what goes in, what comes out, what is checked, and what happens when the check fails. If you cannot fill in the last column, the design is not finished.</p>
<div class="call"><b>Look at real designs.</b> Sixteen <a href="https://seyhunakyurek.com/blog/what-16-agent-workflows-have-in-common">worked designs</a> on seyhunakyurek.com use these patterns, with diagrams and costs. None of them needed a manager agent, because their steps are known.</div>
<p class="small">The rules and mixes are this playbook’s recommendations.</p>""",'Put patterns together')

# ---------- 17 arithmetic
v=lambda p,n,q: f'{100*cp.vote(p,n,q):.1f}%'
need=(.95**5/.95**2)**.2; assert round(100*need)==97
chk=lambda **k: cp.run_step({**cp.DEFAULTS,'right':.95,**k},.5)
c0,c1,c2=chk(),chk(catch=.8),chk(catch=.8,retries=1)
f5=lambda r:(1000*r['right']**5,1000*((1-r['person'])**5-r['right']**5),1000*(1-(1-r['person'])**5))
page(f"""<h1 id="math">The arithmetic of steps</h1>
<p class="lead">You can learn a lot about a design before you build it, with nothing more than multiplication.</p>
<h2 class="first">Steps multiply</h2>
{table(['Each step is right']+[f'{n} steps' for n in (3,5,10,20,50)],[[f'{100*p:g}%']+[f'{100*p**n:.0f}%' for n in (3,5,10,20,50)] for p in (.9,.95,.99,.999)],[25,15,15,15,15,15],'num')}
<p class="small">The chance that every step is right, if errors are independent and none is repaired. An agent that notices a mistake and recovers does better.</p>
<h2>A check turns a silent error into work</h2>
<p>Take five steps at 95%. The check notices 80% of the errors, and half of all second tries repeat the first mistake:</p>
{table(['Of 1,000 cases','Right','Wrong, unnoticed','To a person'],[[t]+[f'{q:.0f}' for q in f5(r)] for t,r in (('No checks',c0),('A check after each step',c1),('A check, and one more try',c2))],[37,21,21,21],'num')}
<p>The check alone makes nothing more accurate. It moves cases from “wrong and unnoticed” to “a person looks”, and that is often worth more.</p>
<h2>Votes help only if the mistakes differ</h2>
{table(['One answer is right','3 votes, mistakes independent','3 votes, half repeated','3 votes, always the same'],[[f'{100*p:.0f}%',v(p,3,0),v(p,3,.5),v(p,3,1)] for p in (.95,.8,.6,.4)],[22,28,25,25],'num')}
<p>If one answer is right less than half the time, voting makes it worse. Fix the question first.</p>
<h2>What a manager has to earn</h2>
<p>A manager adds two steps: splitting and joining. If those are right 95% of the time too, the five workers must each reach about {100*need:.0f}%, and not 95%, just to match a plain chain. Smaller, clearer tasks can earn that.</p>
<h2>History is not free</h2>
<p>In a simple tool loop, every step sends the whole history again. If each step adds 4,000 tokens, step 5 reads 20,000 and step 20 reads 80,000. Twenty steps then read {sum(4000*i for i in range(1,21)):,} tokens in total, which is {sum(range(1,21))/20:.1f} times as much as twenty separate calls. Caching lowers the price of this, not the amount.</p>
<div class="call"><b>Try your own numbers.</b> Two free calculators do this in the browser: <a href="https://seyhunakyurek.com/tools/agent-reliability-calculator">agent reliability</a> and <a href="https://seyhunakyurek.com/tools/agent-loop-cost-calculator">agent loop cost</a>.</div>""",'The arithmetic of steps')

# ---------- 18 example
page(f"""<h1 id="ex">Compare designs before you build</h1>
<p class="lead">This small, real program takes your guesses or measurements for each step and works out what a whole design does. It calls no model. The numbers below are invented.</p>
<pre class="code">git clone https://github.com/seyhunak/agent-patterns-playbook && cd agent-patterns-playbook
python3 src/example/compare_patterns.py            <i># compare the invented designs</i>
python3 src/example/compare_patterns.py --steps    <i># where does each one go wrong?</i></pre>
<h2>One job, seven designs</h2>
<p>The job is to answer a supplier’s claim: read it, find the order, check the contract, work out the amount and write the reply. Each step is right 95% of the time in every design. One call for everything is right 80% of the time.</p>
{table(['Per 1,000 cases','Right','Wrong, unnoticed','To a person','Cost','Seconds each'],[[d,k1(d,'right'),f'<b>{k1(d,"wrong")}</b>',k1(d,'person'),f'${k1(d,"cost")}',f"{r['seconds']:.0f}"] for d,r in RES.items()],[34,11,17,14,10,14],'num')}
<h2>What this shows</h2>
<ul><li><b>Checks were the best buy.</b> Code checks with one more try cut unnoticed errors from {k1(CH,'wrong')} to {k1(CK,'wrong')} for ${k1(CK,'cost')-k1(CH,'cost')} more. They also send {k1(CK,'person')} cases to a person, so plan for that work.</li>
<li><b>Votes gave more right answers, at three times the cost.</b> Use them for the one step that needs them, not for all five.</li>
<li><b>One call beat the plain chain.</b> Splitting the work helps only if the steps get better, or if you check between them.</li>
<li><b>The loop and the manager did worse here,</b> because this job has a known order. They pay for choices that nobody needed.</li></ul>
<p><b>The result follows from the assumptions.</b> If a manager’s workers were right 99% of the time, because each has a small and clear task, it would beat the chain. So measure your steps, and put in the real numbers.</p>
<h2>Use it on your own designs</h2>
<pre class="code">{{"prices": {{"in": 2, "out": 10}},          <i># per million tokens</i>
 "same": 0.5,                            <i># how often a second try repeats the mistake</i>
 "designs": [{{"name": "My chain", "steps": [
   {{"name": "Read", "right": 0.95, "in": 2500, "out": 400, "seconds": 6}},
   {{"name": "Decide", "right": 0.9, "catch": 0.8, "alarm": 0.02, "retries": 1, "votes": 3}}]}}]}}

python3 src/example/compare_patterns.py --data my.json</pre>
<p class="small"><b>catch</b> is the share of errors a check notices, and <b>alarm</b> the share of good results it stops by mistake. The program assumes that one wrong step spoils the case, and that steps fail independently. Real cases are messier, so use it to compare designs, not to promise a result.</p>""",'Compare designs')

# ---------- 19 plan
steps=[('Week 1','50 cases, one call','q'),('Decision 1','Enough already?','d'),('Weeks 2–3','A chain with checks','q'),('Decision 2','Which step fails?','d'),('Weeks 4–5','One pattern, one step','q'),('Decision 3','Did it earn its cost?','d'),('Week 6','Limits and logs','q')]
s=''
for i,(t,b,k) in enumerate(steps):
    X=i*97; f_,st,_=STYLE[k]; s+=box(X,4,88,62,f'<b>{t}</b><br>{b}',f_,st,'s')+(ln(X+88,35,X+97,35) if i<6 else '')
page(f"""<h1 id="plan">Climb one step at a time</h1>
<p class="lead">A six-week plan for one job. You start with the simplest design, and each more complex one has to beat it on the same cases.</p>
{fig('Each step up needs a reason you can measure',svg(70,s,'Week 1 fifty cases and one call, decision 1, weeks 2 to 3 a chain with checks, decision 2, weeks 4 to 5 one pattern for one step, decision 3, week 6 limits and logs.'))}
{table(['Weeks','What to do','Done when'],[
['1. One call','Collect 50 real cases with right answers. Write one good request, with facts and examples','You know how often it is right, and where it fails'],
['2–3. Chain','Write down the steps. Give exact work to code. Add a check after each step','You have a result for each step, and for the whole path'],
['4–5. One change','Take the weakest step, and try one pattern on it: a vote, a test, a router or a tool loop','You ran old and new on the same cases, several times each'],
['6. Limits','Set limits for steps, minutes and money. Log every step. Try the stop switch','A case that runs wild stops by itself, and a person gets it']],[18,46,36])}
<h2>Three decisions, 30 minutes each</h2>
{table(['Decision','The question','What usually follows'],[
['1. Enough already?','Is one call good enough for this job, with a person reading the result?','If yes, stop here, and spend the time on the next job'],
['2. Which step fails?','Which step causes most of the wrong results?','Fix that step. Leave the others alone'],
['3. Did it earn its cost?','Is the new design clearly better, after counting cost and review?','If not, go back. Keep the note about why']],[23,42,35])}
<h2>If you have one day</h2>
<ol><li>Write the steps for ten real cases, and compare the lists.</li>
<li>Mark each step: code, model or person.</li>
<li>Try one call on twenty cases, and count.</li>
<li>Put your guesses into the program on page 18, and change one at a time.</li>
<li>Write down the limit that would stop a run that goes wrong.</li></ol>
<h2>After week six</h2>
<p>Try the simpler design again whenever a new model comes out. Better models often make steps unnecessary, and nobody removes them unless it is somebody’s job. For how much freedom to give the finished system, see the <a href="https://github.com/seyhunak/go-live-playbook">go-live playbook</a>.</p>
<p class="small">This plan is this playbook’s recommendation. It has not been tested as a method, and six weeks is a planning figure, not a promise.</p>""",'Climb one step at a time')

# ---------- 20 checklist
ck=lambda t,L: f'<h2>{t}</h2><ul class="ck">'+''.join(f'<li>{q}</li>' for q in L)+'</ul>'
page(f"""<h1 id="ck">Checklist</h1>
<p class="lead">Print this page, and fill it in for one design. Leave out the boxes that do not apply to your pattern.</p>
<div class="two"><div>
{ck('Before you build',['We measured one good call on real cases','The steps are written down for ten cases','Each step is marked: code, model or person','Exact work is done by code','We compared designs with the same budget'])}
{ck('Every step',['It has one task, and a clear result','Something checks the result','We know how many errors the check finds','A failed check has a next step'])}
{ck('If a model picks the steps',['The list of tools is short','Limits for steps, minutes and money are in code','Risky tools need a person’s approval','Code checks the result, not the claim “done”','The same case was run eight times'])}
</div><div>
{ck('If there are several agents',['One agent with the same budget was tried first','The parts can be done in any order','Handover notes are forms with required fields','Each case has one owner at a time','Two handovers bring in a person','Every claim comes with a source'])}
{ck('Rights',['Each agent has only the rights it needs','Text from outside is treated as data','No agent has private data, outside text and a way out at once'])}
{ck('Every month',['Cost and time per finished case','Which step causes most errors','How often limits were reached','A step or an agent that could go'])}
</div></div>
<div class="call"><b>Our design:</b><div class="card"><span>Job, and cases a month</span><span>Pattern, and why not a simpler one</span><span>Weakest step, and its check</span><span>Limits: steps, minutes, money</span><span>Who takes failed cases</span><span>Next review on</span></div></div>""",'Checklist')

# ---------- 21 sources
AX='https://arxiv.org/abs/'
src=[('LLMs Get Lost In Multi-Turn Conversation, 2025.',AX+'2505.06120'),
('Agentless: Demystifying LLM-based Software Engineering Agents, 2024.',AX+'2407.01489'),
('RouteLLM: Learning to Route LLMs with Preference Data, 2024.',AX+'2406.18665'),
('Large Language Models Cannot Self-Correct Reasoning Yet, ICLR 2024.',AX+'2310.01798'),
('RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation, 2025.',AX+'2505.03275'),
('τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains, 2024.',AX+'2406.12045'),
('LLMs Can’t Plan, But Can Help Planning in LLM-Modulo Frameworks, 2024.',AX+'2402.01817'),
('Towards a Science of Scaling Agent Systems, 2025.',AX+'2512.08296'),
('Why Do Multi-Agent LLM Systems Fail?, 2025.',AX+'2503.13657'),
('How we built our multi-agent research system, Anthropic, 2025.','https://www.anthropic.com/engineering/multi-agent-research-system'),
('Building effective AI agents, Anthropic, 2024.','https://www.anthropic.com/engineering/building-effective-agents')]
page(f"""<h1 class="plain" id="src">Sources</h1><ol class="src">"""+''.join(f'<li>{t}<br><a href="{u}">{u.replace("https://","").replace("www.","")}</a></li>' for t,u in src)+"""</ol>
<h2>How far to trust them</h2>
<p>Sources were consulted in December 2026: the abstract or the passage with the figures quoted here, not every page. They measure different things, so do not compare numbers across pages.</p>
<ul><li><b>Models change quickly.</b> Most tests used models from 2023 to 2025. Newer ones do better, so trust the direction more than the size.</li>
<li><b>Some authors tested their own method.</b> That is true of 2, 3 and 5, and of the vendor’s research system (10).</li>
<li><b>Two come from a company that sells AI models</b> (10, 11). It earns more when you use more tokens, although 11 advises starting simple.</li>
<li><b>One is a position paper</b> (7). It argues a view, and its planning puzzles are not office work.</li>
<li><b>Tests are not your work.</b> School maths, public bug reports and simulated shops are easy to score. Your cases may behave differently.</li></ul>
<h2>What is this playbook’s own</h2>
<p>Most of the patterns are common knowledge, and source 11 describes six of them under other names. The choice of nine, the question on page 3, the rules, the plan and the checklists are this playbook’s recommendations, not findings from these sources.</p>
<p>The figures on pages 17 and 18 are calculated, from invented numbers. The pseudocode on pages 5 to 13 is illustrative and has not been run. The program on page 18 has been run and tested. None of this is legal advice.</p>
<p class="small">This playbook was written with the help of Anthropic’s Claude.</p>
<p class="small"><b>Not affiliated.</b> This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named in it. Names and trademarks belong to their owners.</p>""",'Sources')

CSS=f'''
@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:14px/1.5 "Source Sans 3",sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
.page{{width:794px;height:1122.5px;position:relative;overflow:hidden;break-after:page;background:#fff}}.page:last-child{{break-after:auto}}
.body{{position:absolute;left:60px;right:60px;top:56px;height:1000px}}
footer{{position:absolute;left:60px;right:60px;bottom:28px;display:grid;grid-template-columns:1fr 1fr 1fr;font-size:11.3px;color:{MUT}}}footer span:nth-child(2){{text-align:center}}footer span:last-child{{text-align:right;font-weight:600;color:{INK}}}
h1,h2{{font-family:Archivo,sans-serif;text-wrap:balance}}h1{{font-size:31px;line-height:1.12;font-weight:700;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:16.5px;line-height:1.25;font-weight:650;margin:16px 0 5px}}h2.first{{margin-top:0}}
p{{margin:0 0 9px;text-wrap:pretty}}.lead{{font-size:17px;line-height:1.42;color:#333d50;margin-bottom:13px}}
ul,ol{{margin:0 0 9px;padding-left:18px}}li{{margin-bottom:4px}}sup{{font-size:9px;line-height:0;color:{MUT};margin-left:1px}}
.small,.cap{{font-size:11.6px;line-height:1.42;color:{MUT}}}
figure{{margin:14px 0 13px}}.ft{{font-weight:700;font-size:13.4px;margin-bottom:9px}}.cap{{margin-top:6px}}svg{{display:block;font-family:"Source Sans 3"}}
.fo{{display:flex;align-items:center;justify-content:center;text-align:center;font-size:11.5px;line-height:1.2;color:{INK}}}.fo.b{{font-weight:600;font-size:12px}}.fo.l{{justify-content:flex-start;text-align:left;font-size:12.4px;padding:0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.6px;line-height:1.36;margin:8px 0 12px}}
thead th{{text-align:left;font-weight:700;vertical-align:bottom;border-bottom:1.6px solid {INK};padding:4px 10px 5px 0}}
tbody th,td{{text-align:left;vertical-align:top;padding:4.6px 10px 4.6px 0;border-bottom:1px solid {LINE}}}tbody th{{font-weight:650}}
.num td,.num thead th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}.num tbody th{{font-weight:400}}
.raci td,.raci thead th:not(:first-child){{text-align:center;padding-right:0}}
.chip{{display:inline-block;font-size:11px;line-height:1;padding:4px 7px;border-radius:4px;border:1px solid {HU};background:#fff}}.chip.h{{background:{HU};color:#fff;font-weight:700}}.chip.g{{background:{AG};border-color:{AG};color:#fff;font-weight:600}}.chip.c{{border-color:transparent;color:{MUT};padding:4px 0}}
.call{{background:{SOFT};border-radius:6px;padding:11px 15px;margin:13px 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px}}
pre{{font:11px/1.45 "JetBrains Mono",monospace;background:{SOFT};border-radius:6px;padding:11px 13px;margin:0 0 8px;white-space:pre}}
.key{{display:flex;gap:18px;margin:4px 0 8px;font-weight:600}}.key i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}}
.rules li{{margin-bottom:7px}}.rules li::marker{{font-weight:700}}
nav a{{display:flex;justify-content:space-between;color:{INK};text-decoration:none;padding:5px 0;border-bottom:1px solid {LINE}}}nav a span:last-child{{font-variant-numeric:tabular-nums;color:{MUT}}}
.ck{{list-style:none;padding:0}}.ck li{{padding-left:22px;position:relative}}.ck li::before{{content:"";position:absolute;left:0;top:4px;width:11px;height:11px;border:1.4px solid {INK};border-radius:2px}}
.src{{font-size:11.8px;line-height:1.35}}.src li{{margin-bottom:2px}}.src a{{color:{AG};text-decoration:none}}
.cover{{background:{AG};color:#fff}}.cover svg{{position:absolute;inset:0}}.ct{{position:absolute;left:60px;top:72px;width:660px}}.ct h1{{font-size:66px;line-height:.96;letter-spacing:-.035em;font-weight:750;margin-bottom:22px}}.ct p{{font-size:21px;line-height:1.35;max-width:520px}}
.cb{{position:absolute;left:60px;right:60px;bottom:44px;display:flex;gap:26px;font-size:14px;align-items:center}}.cb .r{{margin-left:auto}}.cb .d{{display:inline-block;width:11px;height:11px;background:{HU};transform:rotate(45deg);margin-right:9px}}.cb .o{{display:inline-block;width:12px;height:12px;border:3px solid #fff;border-radius:50%;margin-right:8px;vertical-align:-1px}}
'''
CSS+=f'''.fo.w{{color:#fff}}.fo.m,b.m{{font-family:"JetBrains Mono",monospace;font-size:11.5px}}code{{font:.88em "JetBrains Mono",monospace}}pre,code,.fo.m,b.m{{font-variant-ligatures:none}}pre i{{font-style:normal;color:{MUT}}}.code{{font-size:10.6px;line-height:1.42}}'''
CSS+=f'''.fo.s{{font-size:11.6px;line-height:1.25}}.n{{font-weight:400;font-size:11.6px;color:{MUT}}}.plain tbody th{{font-weight:400}}
.stat{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px;margin:4px 0 12px}}.stat div{{display:flex;gap:16px;align-items:center}}.stat b{{font:700 46px/1 Archivo;color:{AG};letter-spacing:-.03em}}
.cases{{font-size:12.4px}}.run{{font-size:11.7px;line-height:1.33}}.run td,.run tbody th{{padding-right:12px}}.tight a{{padding:3.6px 0;font-size:13.2px}}h2+.ck li{{margin-bottom:3px}}
.cb .b{{display:inline-block;width:5px;height:15px;background:#fff;margin-right:10px;vertical-align:-2px}}
.card{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 18px;margin-top:10px}}.card span{{border-bottom:1.2px solid {S1};padding-bottom:20px;font-size:12px;color:{MUT}}}a{{color:{AG}}}'''
CSS+=f""".kick{{font:650 12.5px Archivo;color:{AG};margin-bottom:4px}}.wrap{{flex-wrap:wrap;gap:6px 16px}}.wide{{grid-template-columns:1.25fr 1fr}}.two h2:first-child{{margin-top:4px}}.key i{{border-radius:3px}}
.cmp{{font-size:12.2px}}.cmp td,.cmp tbody th{{padding-top:5px;padding-bottom:5px}}.tight h2{{margin-top:9px}}.tight h2:first-child{{margin-top:12px}}.tight a{{padding:2.1px 0;font-size:13px}}
.arch h1{{margin-bottom:9px}}.arch .lead{{margin-bottom:10px}}.arch figure{{margin:10px 0 9px}}.arch li{{margin-bottom:2px}}.arch h2{{margin:10px 0 3px}}.arch td,.arch tbody th{{padding-top:3.6px;padding-bottom:3.6px}}.arch table{{margin:5px 0 0}}.arch .cap{{margin-top:4px}}.arch p{{margin-bottom:4px}}.arch pre{{margin:0}}.arch ul,.arch ol{{margin-bottom:4px}}.arch .ft{{margin-bottom:7px}}
.cb .d{{transform:none;border-radius:3px;width:18px}}.two ul{{margin-bottom:4px}}.two li{{margin-bottom:3px}}"""
os.makedirs('build',exist_ok=True)
open('build/playbook.html','w',encoding='utf-8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The agent patterns playbook</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..800&family=Source+Sans+3:wght@400..700&family=JetBrains+Mono:wght@400;700&display=block" rel="stylesheet"><style>{CSS}</style></head><body>'+''.join(P)+'</body></html>')
