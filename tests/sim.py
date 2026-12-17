# Simulation harness: seeds the 6 Dec backup + sessions from 7/11/14 Dec, then runs JS at chosen dates.
from playwright.sync_api import sync_playwright
import json, datetime
D = json.load(open("/mnt/user-data/uploads/afee3320-gym-log-2026-12-06.json"))
SEED = {"gl-log-v1": D["log"], "gl-sessions-v1": D["sessions"], "gl-plans-v1": D["plans"], "gl-perhand-v1": D["perhand"], "gl-cardio-v1": D["cardio"], "gl-prior-v1": D["prior"], "gl-bw-v1": D["bodyweight"], "gl-setup-v1": D["setups"], "gl-coach-v1": D["coach"]}
ADD = """(()=>{ const mk=(ex,sets,ph)=>({ex, body:bodyOf(ex), helpers:helpersOf(ex), plan:null, sets:sets.map(([kg,r,wu,rpe])=>({kg, reps:r, bw:false, ph:!!ph, wu:!!wu, ...(rpe!=null?{rpe}:{})}))});
  const add=(id,name,wid,date,startH,min,items,cardio)=>{ const st=new Date(date+'T'+startH+':00+08:00').getTime(); const r={id,name,wid,date,start:st,end:st+min*60000,items,cardio:cardio||[]}; wsess.push(r);
    items.forEach(it=>it.sets.forEach(x=>log.push({id:id+Math.random(),ex:it.ex,date,kg:x.kg,reps:x.reps,bw:false,ph:x.ph,sid:id,wu:x.wu,...(x.rpe!=null?{rpe:x.rpe}:{})}))); (cardio||[]).forEach(c=>clog.push({...c,date,sid:id,id:id+'c'})); };
  add('d07','Monday: Upper Strength','W004','2026-12-07','17:30',108,[mk('Barbell Bench Press',[[20,8,1],[82.5,1,1],[92.5,4,0,8.5],[92.5,4,0,9.5],[92.5,4,0,9.5],[92.5,4,0,9]]), mk('Lat Pulldown',[[73,8],[73,8],[73,8],[73,8]]), mk('Seated Barbell Overhead Press',[[50,5],[52.5,5],[52.5,5]]), mk('Barbell Row',[[60,8],[70,8],[70,8]]), mk('Tricep Pushdown',[[22.5,12],[24.8,12],[24.8,12]]), mk('Dumbbell Curl',[[17.5,10],[17.5,10]],1)]);
  add('d09','Tuesday: Lower Strength + Power','W005','2026-12-09','17:30',95,[mk('Back Squat',[[60,5,1],[100,1,1],[112.5,5,0,8],[112.5,5,0,8],[112.5,5,0,8]]), mk('Romanian Deadlift',[[72.5,8],[72.5,8],[72.5,8]]), mk('Belt Squat',[[152.5,10,0,9],[152.5,10,0,8]]), mk('Lying Leg Curl',[[45,10],[45,10],[45,10]]), mk('Leg extensions',[[70,12],[70,12],[70,12]])]);
  add('d11','Thursday: Upper Volume','W007','2026-12-11','16:00',98,[mk('Barbell Bench Press',[[75,1,1],[87.5,8,0,10],[85,8,0,8],[85,7,0,9.5],[85,7]]), mk('Lat Pulldown',[[73,8],[73,8],[73,8]]), mk('Incline Dumbbell Press',[[30,10],[30,10],[30,10]],1), mk('Dumbbell Curl',[[17.5,12],[17.5,12],[17.5,10]],1), mk('Rope Pushdown',[[22.5,15],[22.5,14]]), mk('Barbell Row',[[60,8],[70,8],[70,7]])]);
  add('t14','Monday: Upper Strength','W004','2026-12-14','18:52',103,[mk('Barbell Bench Press',[[20,8,1],[82.5,1,1],[92.5,4,0,8],[92.5,4,0,8],[92.5,4,0,9],[92.5,4,0,8.5],[60,12]]), mk('Lat Pulldown',[[52,10,1],[75.3,6,0,8],[75.3,6,0,8],[75.3,7,0,9],[75.3,8,0,9]]), mk('Seated Barbell Overhead Press',[[50,1,1],[52.5,5,0,8],[52.5,5,0,8.5],[52.5,5,0,8]]), mk('Barbell Row',[[70,8],[70,8],[70,8]]), mk('Tricep Pushdown',[[24.8,12],[24.8,12],[24.8,12]]), mk('Face Pull',[[18,12],[20.3,12],[22.5,17]]), mk('Dumbbell Curl',[[17.5,12],[17.5,11],[17.5,10]],1)],[{type:'row',dist:2000,secs:489}]);
  add('t17','Thursday: Upper Volume','W007','2026-12-17','17:35',88,[mk('Barbell Bench Press',[[20,8,1],[45,5,1],[60,3,1],[75,1,1],[87.5,3,1],[87.5,5,0,9],[82.5,8],[82.5,8,0,9],[82.5,7]]), mk('Barbell Row',[[70,8,0,8],[70,8,0,8.5],[70,8,0,8.5]]), mk('Lat Pulldown',[[52,10,1],[52,10,1],[52,10,1],[75.3,6,0,8],[75.3,6,0,8.5],[75.3,6,0,8.5]]), mk('Incline Dumbbell Press',[[32.5,8,0,9],[32.5,8,0,9],[32.5,8]],1), mk('Dumbbell Lateral Raise',[[7,12,1,7.5],[7,20,1],[9,12,0,8],[9,12,0,8]],1), mk('Dumbbell Curl',[[17.5,12,0,8.5],[17.5,12,0,8.5],[15,12]],1), mk('Rope Pushdown',[[22.5,12,0,7.5],[22.5,12]])]);
  wr(SKEY, wsess); saveLog(); wr(CKEY, clog); })()"""
DAYPLAN = """(()=>{ const P=progAt(); const p=dayPlan(); if(!p) return [P, null]; return [P, p.id+' '+p.name, p.items.map((it,i)=>{const t=targetFor(p,i); return `${it.ex}${it.role?' ['+it.role+']':''}: ${t.sets||it.sets} x ${t.reps??''} @ ${t.kg??'-'} | ${t.why||''}`;})]; })()"""
class Sim:
    def __init__(s, p, when, extra_seed=True):
        s.b = p.chromium.launch(); s.ctx = s.b.new_context(viewport={"width":390,"height":844}, permissions=["clipboard-read","clipboard-write"]); s.pg = s.ctx.new_page(); s.errs=[]
        s.pg.on("pageerror", lambda e: s.errs.append(str(e))); s.pg.on("dialog", lambda d: d.accept())
        s.pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        s.pg.clock.install(time=datetime.datetime.fromisoformat(when))
        s.pg.goto("file:///home/claude/pwa/index.html")
        s.pg.evaluate("s => { localStorage.clear(); for (const k in s) localStorage.setItem(k, JSON.stringify(s[k])); for (let n=1;n<=7;n++) localStorage.setItem('gl-mig-'+n,'1'); localStorage.setItem('lastExport','2026-12-14'); }", SEED)
        s.pg.reload()
        if extra_seed: s.pg.evaluate(ADD); s.pg.reload()
    def at(s, when):   # jump the clock forward (state is kept)
        s.pg.clock.set_system_time(datetime.datetime.fromisoformat(when)); s.pg.reload(); s.pg.wait_for_timeout(150)
    def ev(s, js, *a): return s.pg.evaluate(js, *a)
    def plan(s): return s.ev(DAYPLAN)
    def close(s): s.b.close()
DO = """(a)=>{ const p = a.pid ? a.pid : dayPlan().id; startWorkout(p, a.ready || null); active.items.forEach(it=>{ (it.queue||[]).forEach((q,k)=>{ if (a.skipLast && it.role==='test' && k===it.queue.length-1) return; it.sets.push({kg:q.kg, reps: a.repsDelta && !q.wu ? Math.max(1, q.reps + a.repsDelta) : q.reps, bw:!q.kg, ph:!!it.ph, wu:!!q.wu, ts:Date.now(), ...(q.wu?{}:{rpe:a.rpe})}); }); }); saveActive(); const e = finishWorkout(); render(); return e || viewSid; }"""
def do(S, **a): return S.ev(DO, a)
