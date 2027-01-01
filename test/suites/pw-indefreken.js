// pw-indefreken.js (1 jan, v23.291) - klopt de uitgerekende verleden tijd met de handgeschreven?
//
// WAAROM DEZE SUITE ER IS
//
// Stefan, 1 januari: "mis daar vooral ook de vocabulaire van de onregelmatige werkwoorden."
//
// Gemeten: VERBOS telt 68 werkwoorden, VERBOS_PASADO 33, en conjHeeftTijd() liet alleen die 33 door.
// In het indefinido bestond dus de helft van zijn woordenschat niet, en oefende hij elke dag
// dezelfde drieendertig. v23.291 rekent het indefinido uit in plaats van het op te zoeken, net
// zoals het imperfecto dat al jaren doet.
//
// EN DAARMEE IS EEN TABEL EEN PROEF GEWORDEN
//
// De 33 handgeschreven rijen zijn met de hand nagekeken en jarenlang gebruikt. Twintig daarvan zijn
// regelmatig of regelmatig met een regel. Voor die twintig MOET de rekenregel letter voor letter
// hetzelfde opleveren; doet hij dat niet, dan is de regel fout. Zo zijn bij het bouwen twee fouten
// gevonden die ik zelf niet had gezien: leiste in plaats van leíste, en cabí in plaats van cupe.
//
//     Een rekenregel naast een tabel die hetzelfde zegt, is een rekenregel die je kunt vertrouwen.
//
// WAT DEZE SUITE BEWAAKT
//
//   1. DE REGEL REPRODUCEERT ELKE HANDGESCHREVEN REGELMATIGE RIJ, exact, inclusief accenten.
//   2. EN DE STERKE NIET. Dat is het controlegeval: kwam de regel ook bij tuve en cupe uit, dan zei
//      proef 1 niets en was de tabel overbodig. De tabel hoort nodig te zijn.
//   3. ELK WERKWOORD HEEFT NU EEN VERLEDEN TIJD, en conjHeeftTijd() zegt dat ook, dus de bak waar
//      de Conjugador uit trekt is van 33 naar alles gegroeid.
//   4. DE KLINKERWISSEL GELDT ALLEEN VOOR -IR. perder wordt perdió en niet pirdió; sentir wordt
//      sintió. Dat verschil is precies wat een tweede handgeschreven lijst een keer fout opschrijft.
//   5. EN DE RANDGEVALLEN: seguir wordt siguió (niet segió, want die u hoort bij de g), acerqué,
//      empecé, jugué, leíste met accent.
//   6. HET PERFECTO IS NIET MEEGEGROEID. Dat heeft een voltooid deelwoord nodig en die staan alleen
//      in de tabel. Zonder deze proef zou een volgende ronde dat ongemerkt kunnen meenemen.
const { chromium } = require('playwright');

const U = 'http://localhost:8321/espanol-stefan.html';

// De dertien sterke van deze app, plus caber die er in v23.291 bij kwam. Deze lijst staat hier en
// niet in de app: het is de bewering van de proef, niet van het ding dat zij nakijkt.
const STERK = ['ser', 'estar', 'tener', 'ir', 'hacer', 'poder', 'querer', 'decir',
               'saber', 'poner', 'venir', 'dar', 'ver', 'caber'];

let fout = 0;
function ok(c, m) { if (!c) { fout++; console.log('  ✗ ' + m); } else console.log('  ✓ ' + m); }

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));

  await page.goto(U);
  await page.waitForTimeout(400);
  await page.evaluate(() => { try { localStorage.setItem('espanol-proef-v1', JSON.stringify({ overgeslagen: true })); } catch (e) {} });
  await page.reload();
  await page.waitForTimeout(900);
  await page.fill('input[placeholder="Name"], input[placeholder="Naam"]', 'PwIr' + Date.now());
  await page.click('button:has-text("A2")');
  await page.click('button:has-text("Start")');
  await page.waitForTimeout(900);
  const skip = page.locator('button:has-text("Skip"), button:has-text("Overslaan")');
  if (await skip.count()) await skip.first().click();
  await page.waitForTimeout(600);
  await page.evaluate(() => { S.lang = 'nl'; try { persist(); } catch (e) {} });

  // ---------- 1 en 2: de regel tegen de tabel ----------
  console.log('\n-- 1 en 2. de rekenregel tegen de handgeschreven rijen --');
  const meting = await page.evaluate((sterk) => {
    // de regel draaien ZONDER dat de tabel hem het antwoord voorzegt
    function zonderTabel(v) {
      const bewaar = VERBOS_PASADO[v.inf];
      delete VERBOS_PASADO[v.inf];
      const uit = [0, 1, 2, 3, 4, 5].map(function (p) { return conjIndefinido(v, p); });
      VERBOS_PASADO[v.inf] = bewaar;
      return uit;
    }
    const gelijk = [], anders = [], sterkAnders = [], sterkGelijk = [];
    Object.keys(VERBOS_PASADO).forEach(function (inf) {
      const v = VERBOS.filter(function (x) { return x.inf === inf; })[0];
      if (!v) return;
      const hand = VERBOS_PASADO[inf].i.join('|');
      const regel = zonderTabel(v).join('|');
      const isSterk = sterk.indexOf(inf) !== -1;
      if (regel === hand) { (isSterk ? sterkGelijk : gelijk).push(inf); }
      else { (isSterk ? sterkAnders : anders).push(inf + ': ' + hand + '  tegenover  ' + regel); }
    });
    return { gelijk: gelijk, anders: anders, sterkAnders: sterkAnders, sterkGelijk: sterkGelijk,
             tabel: Object.keys(VERBOS_PASADO).length };
  }, STERK);

  console.log('   tabel: ' + meting.tabel + ' rijen, waarvan ' + meting.gelijk.length +
    ' regelmatig en ' + (meting.sterkAnders.length + meting.sterkGelijk.length) + ' sterk');
  ok(meting.anders.length === 0,
    'de regel reproduceert elke regelmatige handgeschreven rij exact (' + meting.gelijk.length + ')' +
      (meting.anders.length ? '\n      ' + meting.anders.join('\n      ') : ''));
  ok(meting.gelijk.length >= 18,
    'en dat zijn er genoeg om iets te bewijzen (' + meting.gelijk.length + ')');
  ok(meting.sterkGelijk.length === 0,
    'CONTROLE: bij de sterke komt de regel er juist NIET uit, dus de tabel is nodig (' +
      (meting.sterkGelijk.join(', ') || 'geen enkele') + ')');

  // ---------- 3: de bak is gegroeid ----------
  console.log('\n-- 3. elk werkwoord heeft nu een verleden tijd --');
  const bak = await page.evaluate(() => {
    const alles = VERBOS.length;
    const metTabel = VERBOS.filter(function (v) { return !!VERBOS_PASADO[v.inf]; }).length;
    const heeft = VERBOS.filter(function (v) { return conjHeeftTijd(v, 'indefinido'); }).length;
    /* Alleen yo en hij/zij, en dat is geen gemakzucht maar Spaans: bij -ar en -ir is de
       nosotros-vorm in het presente en het indefinido HETZELFDE woord (hablamos, vivimos). Op die
       persoon kun je een terugval dus niet van een echte vorm onderscheiden, en dat is ook meteen
       iets wat een lezer moet weten. */
    const leeg = VERBOS.filter(function (v) {
      return [0, 2].some(function (p) {
        const f = conjIndefinido(v, p);
        return !f || f === v.presente[p];
      });
    }).map(function (v) { return v.inf; });
    const perf = VERBOS.filter(function (v) { return conjHeeftTijd(v, 'perfecto'); }).length;
    return { alles: alles, metTabel: metTabel, heeft: heeft, leeg: leeg, perf: perf };
  });
  console.log('   ' + bak.alles + ' werkwoorden, ' + bak.metTabel + ' in de tabel, ' +
    bak.heeft + ' met een indefinido');
  ok(bak.heeft === bak.alles,
    'conjHeeftTijd zegt van elk werkwoord dat het een indefinido heeft (' + bak.heeft + '/' + bak.alles + ')');
  ok(bak.leeg.length === 0,
    'en bij yo en hij/zij valt er geen enkele terug op zijn presente-vorm (' + (bak.leeg.slice(0, 6).join(' ') || 'geen') + ')');
  ok(bak.heeft > bak.metTabel + 20,
    'de bak is flink groter dan de tabel (' + bak.heeft + ' tegen ' + bak.metTabel + ')');
  ok(bak.perf === bak.metTabel,
    'CONTROLE: het perfecto is NIET meegegroeid, dat heeft nog een voltooid deelwoord nodig (' +
      bak.perf + ')');

  // ---------- 4 en 5: de regels zelf ----------
  console.log('\n-- 4 en 5. de klinkerwissel, de spelling en de accenten --');
  const gevallen = await page.evaluate(() => {
    function vorm(inf, p) {
      const v = VERBOS.filter(function (x) { return x.inf === inf; })[0];
      return v ? conjIndefinido(v, p) : '(geen ' + inf + ')';
    }
    return {
      // de wissel geldt voor -ir en niet voor -er of -ar
      sentir: vorm('sentir', 2), dormir: vorm('dormir', 2), morir: vorm('morir', 2),
      servir: vorm('servir', 2), repetir: vorm('repetir', 2), elegir: vorm('elegir', 2),
      perder: vorm('perder', 2), volver: vorm('volver', 2), pensar: vorm('pensar', 2),
      entender: vorm('entender', 2),
      // seguir: de u hoort bij de g en doet niet mee
      seguir: vorm('seguir', 2),
      // prohibir: proh\u00edbo is een klemtoon en geen wissel
      prohibir: vorm('prohibir', 2),
      // de spelling van yo
      acercar: vorm('acercar', 0), empezar: vorm('empezar', 0), jugar: vorm('jugar', 0),
      // de accenten van leer
      leer1: vorm('leer', 1), leer2: vorm('leer', 2), leer3: vorm('leer', 3),
      // en de sterke blijven staan
      estar: vorm('estar', 0), caber: vorm('caber', 0), hacer: vorm('hacer', 2)
    };
  });
  Object.keys(gevallen).forEach(function (k) { console.log('   ' + k.padEnd(10) + gevallen[k]); });
  ok(gevallen.sentir === 'sintió' && gevallen.dormir === 'durmió' && gevallen.morir === 'murió' &&
     gevallen.servir === 'sirvió' && gevallen.repetir === 'repitió' && gevallen.elegir === 'eligió',
    'een -ir-werkwoord dat in het presente wisselt, wisselt hier in de derde persoon');
  ok(gevallen.perder === 'perdió' && gevallen.volver === 'volvió' && gevallen.pensar === 'pensó' &&
     gevallen.entender === 'entendió',
    'CONTROLE: een -ar- of -er-werkwoord juist niet, ook al wisselt het in het presente wel');
  ok(gevallen.seguir === 'siguió', 'seguir wordt siguió en niet segió: die u hoort bij de g');
  ok(gevallen.prohibir === 'prohibió', 'prohibir wisselt niet: prohíbo is een klemtoon, geen wissel');
  ok(gevallen.acercar === 'acerqué' && gevallen.empezar === 'empecé' && gevallen.jugar === 'jugué',
    'de spellingwissel van yo: c wordt qu, z wordt c, g wordt gu');
  ok(gevallen.leer1 === 'leíste' && gevallen.leer2 === 'leyó' && gevallen.leer3 === 'leímos',
    'leer krijgt zijn y en zijn accenten (' + gevallen.leer1 + ' ' + gevallen.leer2 + ' ' + gevallen.leer3 + ')');
  ok(gevallen.estar === 'estuve' && gevallen.caber === 'cupe' && gevallen.hacer === 'hizo',
    'en de sterke komen onveranderd uit de tabel');

  ok(errs.length === 0, 'geen pagina-fouten: ' + (errs.slice(0, 3).join(' | ') || 'geen'));

  await browser.close();
  console.log(fout ? '\n' + fout + ' GEFAALD' : '\nalles goed');
  process.exit(fout ? 1 : 0);
})().catch(function (e) { console.error(e); process.exit(1); });
