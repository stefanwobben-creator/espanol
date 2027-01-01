# patch-v23.291.py - vijfendertig van de achtenzestig werkwoorden hadden geen verleden tijd.
#
# WAT STEFAN SCHREEF
#
# 1 januari: "heb van A2 de verleden tijd nog niet onder controle, mis daar vooral ook de
# vocabulaire van de onregelmatige werkwoorden."
#
# WAT ER GEMETEN IS
#
# VERBOS telt 68 werkwoorden. VERBOS_PASADO, de tabel waar de Conjugador zijn indefinido uit haalt,
# telt er 33. conjHeeftTijd() laat precies die 33 door, dus in de verleden tijd bestaat de helft van
# zijn woordenschat niet:
#
#     suspirar asentir besar saludar enfadar mover acercar esconder sentar repetir contestar elegir
#     perder pelear rendir aparecer seguir observar entender brillar explotar quemar prohibir avisar
#     cubrir durar tararear bombardear gobernar votar caber morir devolver obedecer servir
#
# Hij oefent dus elke dag dezelfde drieendertig, en de andere vijfendertig komen in het indefinido
# nooit langs. Dat is geen ontbrekende les maar een ontbrekende tabel.
#
# EN DE TABEL IS HET VERKEERDE GEREEDSCHAP
#
# Het imperfecto doet het al anders en doet het al jaren goed: conjImperfecto() rekent hem uit, met
# drie uitzonderingen (ser, ir, ver), en elk werkwoord dat morgen aan VERBOS wordt toegevoegd doet
# meteen mee. Het indefinido kan dat ook. De onregelmatige zijn er dertien in de hele taal voor
# zover deze app ze kent, en die blijven gewoon in de tabel staan.
#
#     Een feit dat in de infinitief staat, hoort niet nog een keer opgeschreven te worden.
#
# DE REGEL, EN WAAR HIJ VANDAAN KOMT
#
#   uitgang     -ar: e, aste, o, amos, asteis, aron        (met accent op e en o)
#               -er en -ir: i, iste, io, imos, isteis, ieron
#   spelling    voor de e van yo: c wordt qu, g wordt gu, z wordt c   (acerque, llegue, empece)
#   klinker     een -ir-werkwoord dat in het presente al van klinker wisselt, wisselt in de derde
#               persoon ook hier: de laatste e van de stam wordt i, de laatste o wordt u.
#               sentir -> sintio, dormir -> durmio, seguir -> siguio, servir -> sirvio.
#               Een -ar- of -er-werkwoord doet dat NIET: perder -> perdio, volver -> volvio.
#   de y        leer -> leyo. Een stam die op een klinker eindigt bij -er of -ir.
#
# Die klinkerwissel wordt niet opgeschreven maar afgelezen uit het werkwoord zelf: staat er in
# presente[0] een andere stam dan in de infinitief, dan wisselt hij. Datzelfde feit stuurt al de
# Rompecabezas-rijen, dus er komt geen tweede lijst bij die het na een aanvulling oneens kan worden.
#
# HOE DIT NA TE REKENEN IS, EN DAT IS HET PUNT
#
# De drieendertig handgeschreven rijen zijn de proef. Twintig daarvan zijn regelmatig of regelmatig
# met een regel, en voor die twintig moet de rekenregel exact hetzelfde opleveren als wat er met de
# hand staat. Doet hij dat niet, dan is de regel fout. De dertien sterke (ser, estar, tener, ir,
# hacer, poder, querer, decir, saber, poner, venir, dar, ver) komen uit de tabel, want die zijn niet
# af te leiden; caber komt erbij, want die is sterk (cupe) en stond er nog niet in.
#
# WAT DIT NIET DOET
#
# Het perfecto blijft aan de tabel hangen. Daar hoort een voltooid deelwoord bij en die zijn bij
# cubrir, morir en devolver onregelmatig; dat is een eigen rondje en niet deze.
import pathlib
import sys

W = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / "claude"))
import patchhulp  # noqa: E402

APP = W / "index.html"
VER = W / "versie.txt"
GEPLAND = "v23.291"

src = APP.read_text(encoding="utf-8")
huidig = VER.read_text(encoding="utf-8").strip()
DOE_APP = "conjIndefinido" not in src


def rep(anker, nieuw, n=1):
    global src
    c = src.count(anker)
    assert c == n, "anker %d keer (verwacht %d): %r" % (c, n, anker[:110])
    src = src.replace(anker, nieuw, n)


if DOE_APP:
    # caber is sterk en stond er niet in de tabel. Hier en niet in de rekenregel, om dezelfde reden
    # als de andere dertien: cupe is niet af te leiden uit caber. De rekenregel maakte er "cabi" van,
    # en dat is precies het geval waarvoor de proef tegen de handgeschreven rijen bestaat.
    rep(
        r'''  ver:       {i:["vi","viste","vio","vimos","visteis","vieron"], part:"visto"}''',
        r'''  ver:       {i:["vi","viste","vio","vimos","visteis","vieron"], part:"visto"},
  /* v23.291: caber hoort bij de sterke en stond er nog niet in. Hij kwam mee met de leeswoorden
     (v23.272) en had daarmee wel een presente maar geen verleden tijd. */
  caber:    {i:["cupe","cupiste","cupo","cupimos","cupisteis","cupieron"], part:"cabido"}''')

    rep(
        r'''function conjVorm(v, p, t){''',
        r'''/* ================= HET INDEFINIDO WORDT UITGEREKEND (v23.291) =================

   Gemeten: VERBOS telt 68 werkwoorden, VERBOS_PASADO 33. In de verleden tijd bestond dus de helft
   van Stefans woordenschat niet, en conjHeeftTijd() liet precies die 33 door. Hij oefende elke dag
   dezelfde drieendertig.

   Het imperfecto doet het al jaren anders en goed: uitrekenen, met drie uitzonderingen. Dit doet
   hetzelfde. De sterke vormen blijven in VERBOS_PASADO staan, want die zijn niet af te leiden; al
   het andere volgt uit de infinitief en uit het presente dat er toch al staat.

   De klinkerwissel van de derde persoon (sintio, durmio, siguio) wordt niet opgeschreven maar
   AFGELEZEN: wisselt het werkwoord in het presente van klinker en eindigt het op -ir, dan wisselt
   hij hier ook. Datzelfde feit stuurt al de rijen van Rompecabezas. Een -ar- of -er-werkwoord doet
   het juist niet (perder wordt perdio, niet pirdio), en dat is precies het soort ding dat je met een
   tweede lijst een keer verkeerd opschrijft.

   De proef staat in pw-indefreken.js en is de strengste die er was: voor de twintig handgeschreven
   rijen die regelmatig zijn moet deze regel exact hetzelfde opleveren. */
var CONJ_INDEF_UIT = {
  ar: ["\u00e9", "aste", "\u00f3", "amos", "asteis", "aron"],
  er: ["\u00ed", "iste", "i\u00f3", "imos", "isteis", "ieron"],
  ir: ["\u00ed", "iste", "i\u00f3", "imos", "isteis", "ieron"]
};
/* De spellingwissel van yo: de klank blijft, de letter verandert. busque, llegue, empece. */
function conjIndefStamYo(stam){
  if(/c$/.test(stam)) return stam.slice(0, -1) + "qu";
  if(/g$/.test(stam)) return stam + "u";
  if(/z$/.test(stam)) return stam.slice(0, -1) + "c";
  return stam;
}
/* Wisselt dit werkwoord in het presente van klinker? Afgelezen uit zijn eigen vormen, accenten
   weggedacht: prohibir schrijft proh\u00edbo en dat is een klemtoon, geen wissel. */
function conjWisseltInPresente(v){
  var stam = String(v.inf || "").slice(0, -2);
  var yo = String((v.presente || [])[0] || "");
  if(!stam || !yo) return false;
  var yoStam = yo.replace(/o$/, "");
  return stripAcc(stam) !== stripAcc(yoStam);
}
/* De derde persoon van een wisselend -ir-werkwoord: de laatste e van de stam wordt i, de laatste o
   wordt u. De LAATSTE, want seguir heeft een u achter de g staan die niets met de wissel te maken
   heeft (segu wordt sigu en niet segi). */
function conjIndefStamDerde(stam){
  var i = Math.max(stam.lastIndexOf("e"), stam.lastIndexOf("o"));
  if(i === -1) return stam;
  return stam.slice(0, i) + (stam.charAt(i) === "e" ? "i" : "u") + stam.slice(i + 1);
}
function conjIndefinido(v, p){
  var tab = VERBOS_PASADO[v.inf];
  if(tab && tab.i) return tab.i[p];          // de tabel wint: daar staan de sterke
  var inf = String(v.inf || "");
  var groep = inf.slice(-2);
  var uit = CONJ_INDEF_UIT[groep];
  if(!uit) return (v.presente || [])[p];     // geen werkwoord om mee te rekenen
  var stam = inf.slice(0, -2);
  var e = uit[p];
  if(p === 0 && groep === "ar") return conjIndefStamYo(stam) + e;
  /* De i van leer krijgt een accent. Staat er een a, e of o voor, dan zou "ei" een tweeklank
     worden en dat is het niet: leiste is twee lettergrepen en leiste drie. Na een u juist niet,
     want daar is het wel een tweeklank (construiste). Zonder deze regel wijkt de rekenregel af van
     de handgeschreven rij van leer, en dat is hoe hij gevonden is. */
  if(groep !== "ar" && /[aeo]$/.test(stam) && (p === 1 || p === 3 || p === 4)){
    return stam + e.replace(/^i/, "\u00ed");
  }
  if(p === 2 || p === 5){
    // de y van leer: een stam die op een klinker eindigt bij -er of -ir, maar niet de u van gu of qu
    if(groep !== "ar" && /[aeiou]$/.test(stam) && !/[gq]u$/.test(stam)){
      return stam + e.replace(/^i/, "y");
    }
    if(groep === "ir" && conjWisseltInPresente(v)) return conjIndefStamDerde(stam) + e;
  }
  return stam + e;
}
function conjVorm(v, p, t){''')

    rep(
        r'''  var d = VERBOS_PASADO[v.inf];
  if(t === "indefinido" && d) return d.i[p];''',
        r'''  var d = VERBOS_PASADO[v.inf];
  /* v23.291: uitgerekend in plaats van opgezocht. conjIndefinido() leest de tabel eerst, dus de
     sterke vormen veranderen niet. */
  if(t === "indefinido") return conjIndefinido(v, p);''')

    rep(
        r'''function conjHeeftTijd(v, t){
  if(t === "presente" || t === "imperfecto") return true;''',
        r'''function conjHeeftTijd(v, t){
  /* v23.291: het indefinido staat hier nu bij, om dezelfde reden als het imperfecto: hij wordt
     uitgerekend, dus elk werkwoord dat de app kent heeft er een. Het perfecto niet: dat heeft een
     voltooid deelwoord nodig en die staan alleen in de tabel. */
  if(t === "presente" || t === "imperfecto" || t === "indefinido") return true;''')

    APP.write_text(src, encoding="utf-8")
    print("index.html: het indefinido wordt uitgerekend, dus alle 68 werkwoorden doen mee")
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
