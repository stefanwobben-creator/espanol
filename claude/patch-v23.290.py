# patch-v23.290.py - de Conjugador zegt wanneer je die vorm gebruikt, en vraagt het ook.
#                    En de avondrun levert weer zinnen af in plaats van alleen opnames.
#
# WAT STEFAN SCHREEF
#
# 1 januari: "ik loop dus flink achter, ben met B1 spaans begonnen, maar heb van A2 de verleden tijd
# nog niet onder controle, mis daar vooral ook de vocabulaire van de onregelmatige werkwoorden maar
# ook de zinnen. Bij vamos voer ik nu iedere dag preterito fuerte in van estar, die ken ik wel maar
# ik weet niet wanneer ik die moet toepassen want dat staat er niet."
#
# Dat laatste klopt letterlijk. De kaart in de Conjugador toont het werkwoord, de persoon, de naam
# van de tijd ("pretérito indefinido") en de Nederlandse naam ("verleden tijd, afgesloten"). Wat er
# niet staat is waar het hem om gaat: wanneer kies je deze en niet die andere verleden tijd.
#
# EN HET STOND AL IN HET BESTAND
#
# CONJ_TIEMPOS draagt per tijd een veld `doet` ("Eén gebeurtenis in een afgesloten periode. Het
# verhaal gaat erdoor vooruit." tegenover "Het toneel waarop het verhaal zich afspeelt"). BROK_SIGNAAL
# draagt de acht signaalwoorden met hun uitleg. Allebei bestonden ze al en allebei komen ze alleen
# langs in de grammatica-wizard, op een plek waar hij vrijwel nooit komt.
#
# Gemeten in zijn laatste profielsnapshot (6 december): het onderwerp indefimperf heeft een kaal
# doosje met 66 antwoorden, maar zijn vier PATROONdoosjes samen negen. Negen vragen, ooit, over
# precies de keuze waar hij nu over schrijft. De stof was er, de route niet.
#
#     Een uitleg die alleen bestaat op de plek waar je nooit komt, bestaat niet.
#
# DRIE DINGEN
#
#   EEN. NA ELK ANTWOORD IN EEN VERLEDEN TIJD STAAT DE TWEELING ERBIJ. Met zijn eigen werkwoord en
#   zijn eigen persoon, want die heeft de app op dat moment in handen:
#
#       estuve    ayer · un día · de repente      één gebeurtenis, afgesloten
#       estaba    antes · siempre · mientras      achtergrond, hoe het wás
#
#   Geen nieuwe tekst: de vormen komen uit conjVorm(), de signaalwoorden uit BROK_SIGNAAL en de
#   regels uit CONJ_TIEMPOS.doet.
#
#   TWEE. EN TWEE KEER PER RONDE VRAAGT HIJ HET. Opgave 4 en 8 van de tien zijn geen vormvraag meer
#   maar een keuzevraag: een signaalwoord, en de twee vormen van hetzelfde werkwoord als knoppen.
#
#       ayer ___        [estuve] [estaba]
#
#   Dit is de hele reden dat deze ronde niet bij EEN stopt. Lezen dat estuve bij ayer hoort is niet
#   hetzelfde als het kiezen, en de app kan dat verschil meten (VanPatten en Cadierno: input
#   verwerken op betekenis, niet op vorm). Het loopt langs dezelfde nakijker als elke andere opgave,
#   want het juiste antwoord is gewoon conjVorm(werkwoord, persoon, de tijd die erbij hoort).
#
#   DRIE, EN DIT IS EEN ANDER VERHAAL. DE AVONDRUN LEVERT AL EEN WEEK GEEN ZINNEN AF.
#
#   "mis daar vooral ook ... de zinnen." De nachtwacht heeft de oorzaak op 25 december gevonden en
#   sindsdien elke nacht opnieuw gemeld, maar het repareren viel buiten zijn taak:
#
#       tools/avondrun-leveren.sh zet alleen de paden apart die als argument meekomen, en past
#       daarna "$BEWAAR/tools/curriculum-lading.json" toe. De stap "Reparatie direct live" in
#       .github/workflows/curriculum.yml geeft dat pad niet mee. De kopie bestaat dus nooit,
#       curriculum-toepassen.js eindigt met 2 ("niets toe te passen"), en het script telt 2 als goed.
#
#   Gevolg: elke nacht groen, hartslag "gepubliceerd", de mp3's landen op main, en geen enkele zin.
#   De zelftest zag het niet omdat die de toepasser vervangt door een stukje dat altijd 2 teruggeeft.
#
#       Een stap die zijn eigen invoer niet apart zet, hangt af van wie hem aanroept.
#       En een uitgang die "niets te doen" en "ik heb het niet gedaan" hetzelfde noemt, meldt niets.
#
#   Het script zet de lading nu zelf apart zodra index.html in de levering staat, en weet daardoor
#   of hij er is. Is index.html er wel en de lading niet, dan stopt de levering met een melding in
#   plaats van groen te worden. En dan is 2 geen goed nieuws meer, want er ligt een lading.
#
# WAT DIT NIET DOET
#
# Dit maakt de verleden tijd niet makkelijker en verandert geen enkele doosregel. En het haalt zijn
# achterstand niet in: daar is de inhaalweek voor, die hier los van staat.
import pathlib
import sys

W = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / "claude"))
import patchhulp  # noqa: E402

APP = W / "index.html"
VER = W / "versie.txt"
LEV = W / "tools" / "avondrun-leveren.sh"
GEPLAND = "v23.290"

src = APP.read_text(encoding="utf-8")
lev = LEV.read_text(encoding="utf-8")
huidig = VER.read_text(encoding="utf-8").strip()
DOE_APP = "cjWanneerHtml" not in src
DOE_LEV = "INDEXMEE" not in lev


def rep(anker, nieuw, n=1):
    global src
    c = src.count(anker)
    assert c == n, "anker %d keer (verwacht %d): %r" % (c, n, anker[:110])
    src = src.replace(anker, nieuw, n)


def repl(anker, nieuw, n=1):
    global lev
    c = lev.count(anker)
    assert c == n, "leveren-anker %d keer (verwacht %d): %r" % (c, n, anker[:110])
    lev = lev.replace(anker, nieuw, n)


if DOE_APP:
    # ---------------- EEN en TWEE: de tweeling, en de keuzevraag ----------------
    rep(
        r'''function pickConjugacion(){''',
        r'''/* ================= WANNEER GEBRUIK JE DEZE VORM? (v23.290) =================

   Stefan, 1 januari: "bij vamos voer ik nu iedere dag preterito fuerte in van estar, die ken ik wel
   maar ik weet niet wanneer ik die moet toepassen want dat staat er niet."

   Hij heeft gelijk en het stond al in het bestand. CONJ_TIEMPOS draagt per tijd een veld `doet`, en
   BROK_SIGNAAL draagt de acht signaalwoorden. Allebei kwamen ze alleen langs in de
   grammatica-wizard. Gemeten in zijn snapshot van 6 december: het onderwerp indefimperf heeft over
   al zijn patroondoosjes samen negen antwoorden. Negen, over precies deze keuze.

   De twee verleden tijden zijn elkaars tweeling: de een betekent niets zonder de ander. Dus staan
   ze naast elkaar, met zijn eigen werkwoord en zijn eigen persoon, want die heeft de app op dat
   moment toch al in handen. */
var CJ_TWEELING = {indefinido:"imperfecto", imperfecto:"indefinido"};
/* De signaalwoorden per tijd, uit BROK_SIGNAAL. Eén lijst, twee lezers: een tweede lijst hier zou
   na één aanvulling iets anders zeggen dan de grammaticales, en dan heeft de app twee meningen. */
function cjSignalen(t){
  var s = (t === "imperfecto") ? "a" : "g";
  var uit = [];
  try {
    BROK_SIGNAAL.forEach(function(x){ if(x.s === s) uit.push(x); });
  } catch(e){ uit = []; }
  return uit;
}
function cjWanneerHtml(v, p, t){
  var ander = CJ_TWEELING[t];
  if(!ander) return "";
  var deze = "", tegen = "";
  try { deze = conjVorm(v, p, t); tegen = conjVorm(v, p, ander); } catch(e){ return ""; }
  if(!deze || !tegen || stripAcc(norm(deze)) === stripAcc(norm(tegen))) return "";
  function regel(vorm, tijd, dik){
    var info = conjTiempo(tijd) || {};
    var sein = cjSignalen(tijd).slice(0, 3).map(function(x){ return x.es; }).join(" \u00b7 ");
    return "<div style='display:flex; gap:8px; align-items:baseline; margin:3px 0'>"+
      "<b style='min-width:5.5em'>"+(dik ? vorm : "<span style='font-weight:400'>"+vorm+"</span>")+"</b>"+
      "<span style='font-size:.82rem'><i>"+sein+"</i><br>"+ct(info.doet, info.doetEn)+"</span></div>";
  }
  return "<div class='card' style='margin-top:8px; text-align:left'>"+
    "<span class='kicker'>"+ct("Wanneer gebruik je welke?","When do you use which?")+"</span>"+
    regel(deze, t, true)+
    regel(tegen, ander, false)+
    "</div>";
}
/* ================= EN TWEE KEER PER RONDE VRAAGT HIJ HET (v23.290) =================

   Lezen dat estuve bij ayer hoort is niet hetzelfde als het kiezen, en alleen het tweede is te
   meten. Opgave 4 en 8 van de tien zijn daarom geen vormvraag maar een keuzevraag: een
   signaalwoord, en de twee vormen van hetzelfde werkwoord als knoppen.

   Er komt geen tweede nakijker aan te pas. Het juiste antwoord is conjVorm(werkwoord, persoon, de
   tijd die bij dat signaalwoord hoort), en dat is precies wat checkConjugador() al vergelijkt. Deze
   opgave draagt alleen een andere kop en een vaste optielijst.

   Alleen in een fase die in een verleden tijd staat. In het presente bestaat de keuze niet, en een
   vraag stellen die maar één antwoord kan hebben is geen vraag. */
var CJ_KEUZE_OP = [3, 7];
function cjKeuzeOpgave(){
  if(!conjRonde || CJ_KEUZE_OP.indexOf(conjRonde.n) === -1) return null;
  var t = conjTiempoActief();
  if(!CJ_TWEELING[t]) return null;
  var pool = [], pers = [];
  try { pool = conjVerbPool(t); pers = conjPersonen(); } catch(e){ return null; }
  if(!pool.length || !pers.length) return null;
  var kand = geschud(cjSignalen(t).concat(cjSignalen(CJ_TWEELING[t])));
  for(var i = 0; i < kand.length; i++){
    var s = kand[i];
    var doel = (s.s === "a") ? "imperfecto" : "indefinido";
    var tegen = CJ_TWEELING[doel];
    var verb = pool[Math.floor(Math.random()*pool.length)];
    var p = pers[Math.floor(Math.random()*pers.length)];
    var a = "", b = "";
    try { a = conjVorm(verb, p, doel); b = conjVorm(verb, p, tegen); } catch(e){ continue; }
    if(!a || !b || stripAcc(norm(a)) === stripAcc(norm(b))) continue;
    return {verb:verb, p:p, t:doel,
            keuze:{sein:s.es, w:s.w, wEn:s.wEn, opties:geschud([a, b])}};
  }
  return null;
}
function pickConjugacion(){
  var keuze = null;
  try { keuze = cjKeuzeOpgave(); } catch(e){ keuze = null; }
  if(keuze) return keuze;''')

    # de kop van de kaart: bij een keuzevraag staat het signaalwoord er, en niet de tijd
    rep(
        r'''      "<p class='muted' style='margin:0 0 2px'>"+v.inf+" <span style='font-weight:400'>("+conjGloss(v)+")</span></p>"+
      "<p class='big' style='margin:4px 0'>"+CONJ_PRONOMBRES[c.p]+"</p>"+''',
        r'''      "<p class='muted' style='margin:0 0 2px'>"+v.inf+" <span style='font-weight:400'>("+conjGloss(v)+")</span></p>"+
      /* v23.290: bij een keuzevraag staat het SIGNAALWOORD op de kaart en de naam van de tijd juist
         niet, want die naam is het antwoord. De persoon blijft staan, kleiner: je moet nog steeds
         weten welke van de twee vormen bij deze persoon hoort. */
      (c.keuze
        ? "<p class='big' style='margin:4px 0'>"+c.keuze.sein+" ___</p>"+
          "<p class='muted' style='margin:0'><b>"+ct("Welke verleden tijd hoort hier?","Which past tense belongs here?")+"</b></p>"+
          "<p class='muted' style='margin:0; font-size:0.82rem'>"+CONJ_PRONOMBRES[c.p]+"</p>"
        : "<p class='big' style='margin:4px 0'>"+CONJ_PRONOMBRES[c.p]+"</p>"+''')

    rep(
        r'''      "<p class='muted' style='margin:0' id='cjTiempoEs'><b>"+conjTiempoLabel(tR)+"</b></p>"+
      "<p class='muted' style='margin:0; font-size:0.82rem' id='cjTiempoNl'>"+ct(conjTiempo(tR) ? conjTiempo(tR).nl : "", conjTiempo(tR) ? conjTiempo(tR).en : "")+"</p>"+''',
        r'''      "<p class='muted' style='margin:0' id='cjTiempoEs'><b>"+conjTiempoLabel(tR)+"</b></p>"+
      "<p class='muted' style='margin:0; font-size:0.82rem' id='cjTiempoNl'>"+ct(conjTiempo(tR) ? conjTiempo(tR).nl : "", conjTiempo(tR) ? conjTiempo(tR).en : "")+"</p>")+''')

    # en de fasekaart verraadt het antwoord, dus die gaat er bij een keuzevraag af
    rep(
        r"""    "<span class='kicker' id='cjKicker'>" + conjugadorKickerTekst() + "</span>"+
    "<p class='muted'>" + fx("cjIntro") + "</p>"+
    conjFaseKaartHtml()+""",
        r"""    "<span class='kicker' id='cjKicker'>" + conjugadorKickerTekst() + "</span>"+
    /* v23.290: bij een keuzevraag gaat de fasekaart eraf, en met reden. Die kaart noemt de tijd van
       de FASE waar je staat ("pretérito indefinido"), en het juiste antwoord hoort bij het
       signaalwoord van deze vraag. Dat is in bijna de helft van de trekkingen de andere tijd, dus
       de kaart zou of het antwoord verklappen of ernaast zitten. Allebei is erger dan hem even
       wegdoen. De intro gaat om dezelfde reden mee: "typ de juiste vervoeging" klopt hier niet. */
    (c.keuze
      ? "<p class='muted'>" + ct("Je kent de vorm. Hoort hij hier?",
                                 "You know the form. Does it belong here?") + "</p>"
      : "<p class='muted'>" + fx("cjIntro") + "</p>" + conjFaseKaartHtml())+""")

    # het antwoordblok: een keuzevraag is altijd meerkeuze, met de twee vormen
    rep(
        r'''  var c = conjIdx, v = c.verb, t = c.t || "presente";
  var modus = cjHuidigeModus(v, c.p, t);
  var el = document.getElementById("cjBody");
  if(!el) return;
  var html = moeilijkModusHtml("cjModus", modus);''',
        r'''  var c = conjIdx, v = c.verb, t = c.t || "presente";
  /* v23.290: een keuzevraag is altijd meerkeuze, en heeft geen schuifje. Zelf intypen zou de vraag
     veranderen in "schrijf de vorm op", en dat is juist de vraag die hij al kan. */
  var modus = c.keuze ? "makkelijk" : cjHuidigeModus(v, c.p, t);
  var el = document.getElementById("cjBody");
  if(!el) return;
  var html = c.keuze ? "" : moeilijkModusHtml("cjModus", modus);''')

    rep(
        r'''    if(!mk.opties) mk.opties = cjMeerkeuzeOpties(v, c.p, t);''',
        r'''    if(!mk.opties) mk.opties = c.keuze ? c.keuze.opties.slice() : cjMeerkeuzeOpties(v, c.p, t);''')

    # en de uitleg onder het antwoord
    rep(
        r'''  } else {
    conjRonde.streak = 0;
  }''',
        r'''  } else {
    conjRonde.streak = 0;
  }
  /* v23.290: en dan de tweeling eronder, met zijn eigen werkwoord. Na het antwoord en niet ervoor:
     uitleg vlak vóór de vraag meet of je net gelezen hebt en niet of je het weet (Kornell en Bjork,
     en dezelfde reden waarom de drill sinds v23.261 niet meetelt voor het doosje). */
  if(c.keuze){
    html += "<p class='muted' style='margin-top:6px'>"+ct(c.keuze.w, c.keuze.wEn || c.keuze.w)+"</p>";
  }
  try { html += cjWanneerHtml(v, c.p, t); } catch(e){}''')

    APP.write_text(src, encoding="utf-8")
    print("index.html: de Conjugador zegt wanneer, en vraagt het twee keer per ronde")
else:
    print("index.html: stond er al")

if DOE_LEV:
    # ---------------- DRIE: de avondrun zet zijn eigen lading apart ----------------
    repl(
        r'''  N=1
  while [ "$N" -le "$POGINGEN" ]; do''',
        r'''  # v23.290: EN DE LADING VAN INDEX.HTML HOORT DAAR OOK BIJ, OOK AL STAAT HIJ NIET IN DE LIJST.
  #
  # Wat hier een week misging. Stap 3 hieronder past "$BEWAAR/tools/curriculum-lading.json" toe,
  # maar de aanroeper in curriculum.yml geeft dat pad niet mee, dus de lus hierboven zette het nooit
  # apart. De toepasser kreeg een bestand dat niet bestaat, eindigde op 2 ("niets toe te passen"),
  # en 2 gold als goed. Resultaat: elke nacht groen, hartslag "gepubliceerd", de mp3's op main, en
  # geen enkele zin. De nachtwacht vond het op 25 december en meldde het daarna elke nacht opnieuw.
  #
  #     Een stap die zijn eigen invoer niet apart zet, hangt af van wie hem aanroept.
  #
  # Dus zet hij hem nu zelf apart, en weet hij of hij er is. De stap in curriculum.yml draait alleen
  # als er een reparatie te leveren valt, dus index.html zonder lading is geen stille dag maar een
  # fout, en die hoort hardop.
  INDEXMEE=0
  for PAD in "$@"; do
    [ "$PAD" = "index.html" ] && INDEXMEE=1
  done
  if [ "$INDEXMEE" = "1" ]; then
    if [ -s "$WORTEL/tools/curriculum-lading.json" ]; then
      mkdir -p "$BEWAAR/tools"
      cp "$WORTEL/tools/curriculum-lading.json" "$BEWAAR/tools/curriculum-lading.json"
    else
      echo "::warning::index.html staat in de levering maar tools/curriculum-lading.json ontbreekt of is leeg; er valt niets toe te passen"
      rm -rf "$BEWAAR"
      return 1
    fi
  fi

  N=1
  while [ "$N" -le "$POGINGEN" ]; do''')

    repl(
        r'''          node tools/curriculum-toepassen.js "$BEWAAR/tools/curriculum-lading.json"
          TCODE=$?
          # 2 betekent "niets toe te passen", en dat is geen mislukking.
          [ "$TCODE" = "0" ] || [ "$TCODE" = "2" ] || exit 1''',
        r'''          node tools/curriculum-toepassen.js "$BEWAAR/tools/curriculum-lading.json"
          TCODE=$?
          # v23.290: hier stond dat 2 ("niets toe te passen") ook goed was. Dat klopte zolang niemand
          # wist of er een lading lag. Nu weten we het wel: zonder lading zijn we hierboven al
          # gestopt, dus 2 betekent hier dat de toepasser de lading niet heeft genomen. Dat is de
          # stille mislukking waar deze ronde over gaat, en die hoort een rode run te zijn.
          [ "$TCODE" = "0" ] || exit 1''')

    # de zelftest zag dit niet, want hij gaf de toepasser een stukje dat altijd 2 teruggeeft
    repl(
        r'''  mkdir -p "$W/run/tools"
  printf '%s\n' '#!/usr/bin/env node' \
    'require("fs").writeFileSync(process.env.PROEF_SPOOR, "aangeroepen");' \
    'process.exit(2);' > "$W/run/tools/curriculum-toepassen.js"
  SPOOR="$W/toepassen-aangeroepen"
  rm -f "$SPOOR"
  (cd "$W/main-kant" && echo "van de andere schrijver" > index.html && git add -A && \
     git commit -qm "andere schrijver raakt index.html aan" && git push -q origin HEAD:main)
  echo "wat de bot vannacht schreef" > "$W/run/index.html"
  echo "v99.99" > "$W/run/versie.txt"
  (cd "$W/run" && WORTEL="$W/run" PROEF_SPOOR="$SPOOR" POGINGEN=3 \
     sh "$WORTEL_SCRIPT" "proef: index als lading" index.html versie.txt tools/avondrun-hart.json >/dev/null 2>&1)
  ok "$?" "de levering slaagt met index.html erbij"
  [ -f "$SPOOR" ]
  ok "$?" "de lading wordt toegepast in plaats van het bestand gekopieerd"
  (cd "$W/main-kant" && git fetch -q origin main && git reset --hard -q FETCH_HEAD)
  [ "$(cat "$W/main-kant/index.html" 2>/dev/null)" = "van de andere schrijver" ]
  ok "$?" "CONTROLE: main houdt de index.html van de andere schrijver, niet die van de run"
  [ "$(cat "$W/main-kant/versie.txt" 2>/dev/null)" != "v99.99" ]
  ok "$?" "CONTROLE: en versie.txt van de run ook niet, want dat nummer hoort bij het toepassen"''',
        r'''  # v23.290: DRIE GEVALLEN IN PLAATS VAN EEN, WANT HET ENE WAS JUIST HET KAPOTTE.
  #
  # Hier stond precies één proef: een toepasser-stukje dat altijd 2 teruggeeft, en de eis dat de
  # levering dan slaagt. Dat is letterlijk de bug van 25 december, vastgelegd als gewenst gedrag.
  # Zolang die proef groen stond kon geen enkele nacht deze fout melden.
  #
  #     Een proef die de stille mislukking als uitkomst vastlegt, bewaakt de mislukking.
  mkdir -p "$W/run/tools"
  SPOOR="$W/toepassen-aangeroepen"
  (cd "$W/main-kant" && echo "van de andere schrijver" > index.html && git add -A && \
     git commit -qm "andere schrijver raakt index.html aan" && git push -q origin HEAD:main)
  echo "wat de bot vannacht schreef" > "$W/run/index.html"
  echo "v99.99" > "$W/run/versie.txt"

  # GEVAL 1: index.html in de levering, geen lading. Dit is de nacht van 25 december tot nu.
  rm -f "$SPOOR" "$W/run/tools/curriculum-lading.json"
  printf '%s\n' '#!/usr/bin/env node' \
    'require("fs").writeFileSync(process.env.PROEF_SPOOR, "aangeroepen");' \
    'process.exit(2);' > "$W/run/tools/curriculum-toepassen.js"
  (cd "$W/run" && WORTEL="$W/run" PROEF_SPOOR="$SPOOR" POGINGEN=1 \
     sh "$WORTEL_SCRIPT" "proef: index zonder lading" index.html versie.txt tools/avondrun-hart.json >/dev/null 2>&1)
  [ "$?" != "0" ]
  ok "$?" "index.html zonder lading is een FOUT en geen groene nacht"
  [ ! -f "$SPOOR" ]
  ok "$?" "CONTROLE: en de toepasser is dan niet eens aangeroepen"

  # GEVAL 2: met een lading, en een toepasser die hem neemt. Dit is de goede nacht.
  echo '{"zinnen":[]}' > "$W/run/tools/curriculum-lading.json"
  rm -f "$SPOOR"
  printf '%s\n' '#!/usr/bin/env node' \
    'const fs = require("fs");' \
    'fs.writeFileSync(process.env.PROEF_SPOOR, fs.readFileSync(process.argv[2], "utf8"));' \
    'fs.writeFileSync("index.html", "van de andere schrijver, plus de zinnen van vannacht");' \
    'process.exit(0);' > "$W/run/tools/curriculum-toepassen.js"
  (cd "$W/run" && WORTEL="$W/run" PROEF_SPOOR="$SPOOR" POGINGEN=3 \
     sh "$WORTEL_SCRIPT" "proef: index als lading" index.html versie.txt tools/avondrun-hart.json >/dev/null 2>&1)
  ok "$?" "de levering slaagt met index.html en een lading erbij"
  [ "$(cat "$SPOOR" 2>/dev/null)" = '{"zinnen":[]}' ]
  ok "$?" "en de toepasser krijgt de LADING van deze run te zien, niet een pad dat niet bestaat"
  (cd "$W/main-kant" && git fetch -q origin main && git reset --hard -q FETCH_HEAD)
  [ "$(cat "$W/main-kant/index.html" 2>/dev/null)" = "van de andere schrijver, plus de zinnen van vannacht" ]
  ok "$?" "CONTROLE: main houdt het werk van de andere schrijver en krijgt de zinnen erbij"
  [ "$(cat "$W/main-kant/versie.txt" 2>/dev/null)" != "v99.99" ]
  ok "$?" "CONTROLE: en versie.txt van de run landt niet, want dat nummer hoort bij het toepassen"

  # GEVAL 3: met een lading, en een toepasser die hem laat liggen. Dit moet rood zijn.
  echo "wat de bot vannacht schreef" > "$W/run/index.html"
  rm -f "$SPOOR"
  printf '%s\n' '#!/usr/bin/env node' \
    'require("fs").writeFileSync(process.env.PROEF_SPOOR, "aangeroepen");' \
    'process.exit(2);' > "$W/run/tools/curriculum-toepassen.js"
  (cd "$W/run" && WORTEL="$W/run" PROEF_SPOOR="$SPOOR" POGINGEN=1 \
     sh "$WORTEL_SCRIPT" "proef: lading blijft liggen" index.html versie.txt tools/avondrun-hart.json >/dev/null 2>&1)
  [ "$?" != "0" ]
  ok "$?" "CONTROLE: een lading die blijft liggen is ook een fout, ook al zegt de toepasser 2"
  rm -f "$W/run/tools/curriculum-lading.json"''')

    LEV.write_text(lev, encoding="utf-8")
    print("tools/avondrun-leveren.sh: de lading gaat mee, en 2 is geen goed nieuws meer")
else:
    print("tools/avondrun-leveren.sh: stond er al")

nieuw, doe_ver, reden = patchhulp.nummerKiezen(huidig, GEPLAND, DOE_APP or DOE_LEV)
if reden:
    print("LET OP: " + reden)
if doe_ver:
    patchhulp.zetVersie(APP, VER, huidig, nieuw)
    print("versie.txt: %s -> %s" % (huidig, nieuw))
else:
    print("versie.txt: stond al op " + huidig)
