# patch-v23.292.py - je zit halverwege B1 op school, en de app houdt je op les dertien.
#
# WAT STEFAN SCHREEF
#
# 1 januari: "okay maar pas je nu vamos aan? A2 is de basis he maar ik zit ook al halverwege in
# cervantes B1."
#
# WAT ER GEMETEN IS
#
# Zijn spoor telt 34 lessen: tien van AULA 2 (A2) en vierentwintig die de curriculum-bot erachter
# heeft geschreven (b1-11 tot en met b1-34, niveau B1). Hij heeft er twaalf af, dus hij staat op
# les dertien.
#
# En lessonUnlocked() laat precies een les tegelijk door:
#
#     function lessonUnlocked(i){ ... return lessonOpen(ls[i-1]); }
#
# Wil hij de les openen die bij zijn Cervantes-les van deze week hoort, bijvoorbeeld b1-20 over geld
# en uitgaven, dan moet hij eerst les 13 tot en met 19 afmaken. Die ladder is goed voor iemand die
# bij nul begint en alleen deze app heeft. Voor iemand die twee keer per week in een B1-klas zit is
# het een hek om een weiland waar hij al in staat.
#
#     Een volgorde is een voorstel. Een slot op een deur waar je al doorheen bent, is een fout.
#
# WAT ER VERANDERT, EN WAT NADRUKKELIJK NIET
#
# Een les op slot krijgt een knop: "deze doe ik op cursus". Daarmee gaat die ENE les open, en verder
# niets. De lessen ertussen blijven staan waar ze staan en worden niet als gedaan gemerkt.
#
# En de dagles blijft op de ladder lopen. Dat is het hele punt van zijn eigen zin: A2 is de basis.
# huidigeLes() kijkt daarom naar lessonUnlocked() en niet naar wat hij zelf heeft opengezet; de
# dagkaart blijft dus gewoon aan les dertien werken terwijl hij er zijn B1-les naast doet. Twee
# sporen in plaats van een sprong.
#
#     Zou de dagles meespringen, dan was dit geen tweede spoor maar een omweg om de basis heen,
#     en precies daar is hij naar eigen zeggen op vastgelopen.
#
# WAT EEN OPENGEZETTE LES WEL MEENEEMT
#
# Zijn woorden, zinnen en toetsjes. Een les die je doet en waarvan de woorden niet in je doosjes
# komen is geen les maar een bladzijde. allowedWordIds(), allowedSentIds(), de woordpoort en de
# toetsjeskiezer kijken daarom naar lessonOpenbaar(); alleen de dagles blijft bij lessonUnlocked().
import pathlib
import sys

W = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / "claude"))
import patchhulp  # noqa: E402

APP = W / "index.html"
VER = W / "versie.txt"
GEPLAND = "v23.292"

src = APP.read_text(encoding="utf-8")
huidig = VER.read_text(encoding="utf-8").strip()
DOE_APP = "lessonOpenbaar" not in src


def rep(anker, nieuw, n=1):
    global src
    c = src.count(anker)
    assert c == n, "anker %d keer (verwacht %d): %r" % (c, n, anker[:110])
    src = src.replace(anker, nieuw, n)


if DOE_APP:
    rep(
        r'''function lessonUnlocked(i){
  var ls = tLessons();
  if(i===0) return true;
  var prev = ls[i-1];
  if(prev.stub) return false;
  return lessonOpen(prev);
}''',
        r'''function lessonUnlocked(i){
  var ls = tLessons();
  if(i===0) return true;
  var prev = ls[i-1];
  if(prev.stub) return false;
  return lessonOpen(prev);
}
/* ================= EN DE LES DIE JE OP CURSUS DOET (v23.292) =================

   Stefan, 1 januari: "A2 is de basis he maar ik zit ook al halverwege in cervantes B1."

   Zijn spoor telt 34 lessen (tien A2 van AULA, vierentwintig B1 van de curriculum-bot) en hij heeft
   er twaalf af. De ladder hierboven laat er een tegelijk door, dus de les die bij zijn
   Cervantes-week hoort ligt zeven sloten verderop. Die ladder klopt voor wie alleen deze app heeft;
   voor wie twee keer per week in een B1-klas zit is hij een hek om een weiland waar hij al in staat.

   S.lesVrij is wat hij zelf heeft opengezet, per les, en verder niets: de lessen ertussen blijven
   dicht en worden niet als gedaan gemerkt. Dit is geen sprong maar een tweede spoor.

   WAAR DIT WEL GELDT EN WAAR NIET. Overal waar het om materiaal gaat (woorden, zinnen, toetsjes,
   de woordpoort) telt een opengezette les mee, want een les waarvan de woorden niet in je doosjes
   komen is geen les maar een bladzijde. huidigeLes() kijkt juist NIET hierheen: de dagkaart blijft
   op de ladder lopen, en dat is precies wat "A2 is de basis" betekent. Zou de dagles meespringen,
   dan was dit een omweg om de basis heen in plaats van een spoor ernaast. */
function lessonVrij(id){
  try { return !!(S.lesVrij && S.lesVrij[id]); } catch(e){ return false; }
}
function lessonOpenbaar(i){
  var ls = tLessons();
  var l = ls[i];
  if(!l || l.stub) return false;
  return lessonUnlocked(i) || lessonVrij(l.id);
}
function lessonZetVrij(id){
  S.lesVrij = S.lesVrij || {};
  S.lesVrij[id] = today();
  persist();
}''')

    # het materiaal van een opengezette les telt mee
    rep(
        r'''  for(var i=0;i<ls.length;i++){ if(!ls[i].stub && lessonUnlocked(i)) out = out.concat(ls[i].words); }''',
        r'''  /* v23.292: ook wat je zelf hebt opengezet, anders leer je een les waarvan de woorden nooit
     in je doosjes komen. */
  for(var i=0;i<ls.length;i++){ if(lessonOpenbaar(i)) out = out.concat(ls[i].words); }''')

    rep(
        r'''  for(var i=0;i<ls.length;i++){ if(!ls[i].stub && lessonUnlocked(i)) out = out.concat(ls[i].sents); }''',
        r'''  for(var i=0;i<ls.length;i++){ if(lessonOpenbaar(i)) out = out.concat(ls[i].sents); }''')

    rep(
        r'''    tLessons().forEach(function(l, i){
      if(l.stub || !lessonUnlocked(i)) return;
      l.words.forEach(function(id){ inLes[id] = 1; });
    });''',
        r'''    tLessons().forEach(function(l, i){
      if(!lessonOpenbaar(i)) return;
      l.words.forEach(function(id){ inLes[id] = 1; });
    });''')

    rep(
        r'''    if(lsAlle[i2].stub || !lessonUnlocked(i2)) continue;''',
        r'''    if(!lessonOpenbaar(i2)) continue;''')

    # en de lijst laat hem openzetten
    rep(
        r'''      var unlocked = lessonUnlocked(i) && !l.stub;
      var p = l.stub ? null : lessonProgress(l);
      var status, cls = "lesson";
      if(l.stub){
        status = "🔜"; cls += " locked";
      } else if(p.done){
        status = "✓"; cls += " done";
      } else if(lessonUnlocked(i)){
        status = "▶";
      } else {
        status = "🔒"; cls += " locked";
      }''',
        r'''      var unlocked = lessonOpenbaar(i);
      var p = l.stub ? null : lessonProgress(l);
      var status, cls = "lesson";
      if(l.stub){
        status = "🔜"; cls += " locked";
      } else if(p.done){
        status = "✓"; cls += " done";
      } else if(unlocked){
        /* v23.292: een les die je zelf hebt opengezet krijgt een eigen teken. Niet om hem te
           onderscheiden van een verdiende les maar om te laten zien dat de ladder hem nog niet had
           bereikt: je loopt er naast, niet voor. */
        status = lessonVrij(l.id) && !lessonUnlocked(i) ? "▶ ✎" : "▶";
      } else {
        status = "🔒"; cls += " locked";
      }''')

    rep(
        r'''      var sub = lesDoel(l);
      if(l.stub){ sub += ct(" · volgt in de wekelijkse update", " · coming in the weekly update"); }
      else if(p && !p.done && lessonUnlocked(i)){''',
        r'''      var sub = lesDoel(l);
      if(l.stub){ sub += ct(" · volgt in de wekelijkse update", " · coming in the weekly update"); }
      else if(p && !p.done && unlocked){''')

    rep(
        r'''      html += "<div class='"+cls+"' data-les='"+(l.stub||!lessonUnlocked(i)?"":l.id)+"'>"+
        "<div class='lnum'>"+l.num+"</div>"+
        "<div class='lbody'><b>"+l.titel+"</b><span>"+sub+"</span></div>"+
        "<div class='lstatus'>"+status+"</div></div>";''',
        r'''      html += "<div class='"+cls+"' data-les='"+(unlocked ? l.id : "")+"'>"+
        "<div class='lnum'>"+l.num+"</div>"+
        "<div class='lbody'><b>"+l.titel+"</b><span>"+sub+"</span>"+
          /* v23.292: de knop zit in de rij en niet in een apart menu, want hij hoort bij die ene
             les. Alleen op een les die nog dicht zit en die echt bestaat. */
          (!unlocked && !l.stub
            ? "<button type='button' class='ghost lesvrij' data-vrij='"+l.id+"' "+
              "style='margin-top:6px; padding:4px 10px; font-size:.78rem'>"+
              ct("Deze doe ik op cursus","I'm doing this one in class")+"</button>"
            : "")+
        "</div>"+
        "<div class='lstatus'>"+status+"</div></div>";''')

    rep(
        r'''  el.querySelectorAll(".lesson").forEach(function(el2){
    var lid = el2.getAttribute("data-les");
    if(lid){ el2.onclick = function(){
      var l = findLesson(lid);
      if(!l) return;
      // de lesweergave woont in tab-lessen; daar moeten we eerst heen
      show("lessen");
      openLesson(l);
    }; }
  });''',
        r'''  el.querySelectorAll(".lesson").forEach(function(el2){
    var lid = el2.getAttribute("data-les");
    if(lid){ el2.onclick = function(){
      var l = findLesson(lid);
      if(!l) return;
      // de lesweergave woont in tab-lessen; daar moeten we eerst heen
      show("lessen");
      openLesson(l);
    }; }
  });
  /* v23.292: en de knop om er een open te zetten. stopPropagation, anders opent de rij zich
     tegelijk en zie je het lijstje nooit bijwerken. */
  el.querySelectorAll("[data-vrij]").forEach(function(b){
    b.onclick = function(ev){
      if(ev && ev.stopPropagation) ev.stopPropagation();
      lessonZetVrij(b.getAttribute("data-vrij"));
      renderCursus();
    };
  });''')

    APP.write_text(src, encoding="utf-8")
    print("index.html: een les op slot kun je openzetten als je hem op cursus doet")
else:
    print("index.html: stond er al")

nieuw, doe_ver, reden = patchhulp.nummerKiezen(huidig, GEPLAND, DOE_APP)
if reden:
    print("LET OP: " + reden)
if doe_ver:
    patchhulp.zetVersie(APP, VER, huidig, nieuw)
    print("versie.txt: %s -> %s" % (huidig, nieuw))
else:
    print("versie.txt: stond al op " + huidig)
