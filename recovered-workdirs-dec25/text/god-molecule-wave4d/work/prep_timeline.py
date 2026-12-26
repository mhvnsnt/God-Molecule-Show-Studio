import json, os
BASE=os.path.expanduser("~/workspace/god-molecule-wave4d/work")
edl=json.load(open(os.path.join(BASE,"edl.json")))
offsets=edl["sequence"]["offsets"]
def map_time(ln,raw):
    for s in edl[str(ln)]["segments"]:
        if s["raw_start"]-0.01<=raw<=s["raw_end"]+0.01:
            return offsets[str(ln)]+s["master_start"]+(raw-s["raw_start"])
    best=min(edl[str(ln)]["segments"],key=lambda s:min(abs(raw-s["raw_start"]),abs(raw-s["raw_end"])))
    return offsets[str(ln)]+best["master_start"]+max(0,min(raw-best["raw_start"],best["raw_end"]-best["raw_start"]))
PHRASES={
1:[(0.5,3.7,"Oh yeah, what the fuck is this?"),(13.5,15.2,"Oh— oh, what?"),(15.5,16.3,"Oh, hey."),
   (16.8,18.2,"I didn't see you there."),(21.1,22.8,"How long were you there?"),
   (24.7,27.2,"I was just busy working on a couple things."),(30.2,32.9,"The universe is vast and expansive."),
   (35.3,36.5,"Let me show you.")],
2:[(0.5,5.6,"So this is the inside of my head,"),(7.9,10.6,"and these are my thoughts,"),
   (12.9,16.0,"and those over there, those are my ideas."),(17.5,19.3,"You don't want to mess with those."),
   (23.2,25.6,"Oh shit."),(27.0,29.9,"Don't tell me. He's right behind me,"),(30.2,31.6,"isn't he?"),
   (33.7,36.2,"My deepest, darkest fears."),(37.7,39.5,"Yeah, let's just ignore that.")],
3:[(0.8,3.3,"Okay, now that we've gotten away from that"),(5.0,8.4,"and avoided that bullshit,"),
   (10.0,11.6,"back to what I was saying:"),(14.8,18.9,"the world is just worlds on top of worlds"),
   (19.6,22.4,"on top of thoughts on top of ideas"),(23.0,25.2,"on top of imagination,"),
   (26.4,29.6,"and it all starts with one little spark"),(30.8,33.0,"within an atom,"),
   (34.7,36.2,"on an atomic scale—"),(38.0,39.2,"the molecule.")],
4:[(1.9,4.6,"And all of this is just to tell you,"),(6.0,8.4,"I know nothing."),
   (11.5,13.4,"What you're looking at right now,"),(14.6,15.7,"it's nothing."),
   (16.9,18.6,"It doesn't exist."),(20.1,22.0,"I'm not real."),
   (24.0,26.4,"But that doesn't change one thing."),(28.3,29.7,"You are."),(31.0,32.6,"And I know it.")]}
subs=[]
for ln,ph in PHRASES.items():
    for a,b,txt in ph:
        subs.append({"line":ln,"raw_start":a,"raw_end":b,"start":round(map_time(ln,a),3),
                     "end":round(map_time(ln,b),3),"text":txt})
json.dump({"subs":subs,"sequence_duration":edl["sequence"]["duration"],"offsets":offsets},
          open(os.path.join(BASE,"promo_timeline.json"),"w"),indent=1)
for s in subs: print(s["line"],s["start"],s["end"],s["text"])
# dialog text per line for Rhubarb
for ln,ph in PHRASES.items():
    open(os.path.join(BASE,f"dialog_line{ln}.txt"),"w").write(" ".join(p[2] for p in ph)+"\n")
