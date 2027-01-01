// pw-wanneer.js (1 jan, v23.290) - staat er bij de vorm ook wanneer je hem gebruikt?
//
// WAAROM DEZE SUITE ER IS
//
// Stefan, 1 januari: "bij vamos voer ik nu iedere dag preterito fuerte in van estar, die ken ik wel
// maar ik weet niet wanneer ik die moet toepassen want dat staat er niet."
//
// Hij had gelijk en de stof lag er al. CONJ_TIEMPOS draagt per tijd een veld `doet`, BROK_SIGNAAL
// draagt de acht signaalwoorden, en allebei kwamen ze alleen langs in de grammatica-wizard. Gemeten
// in zijn snapshot van 6 december: het onderwerp indefimperf heeft over al zijn patroondoosjes
// samen negen antwoorden. Negen, over precies die keuze.
//
//     Een uitleg die alleen bestaat op de plek waar je nooit komt, bestaat niet.
//
// WAT DEZE SUITE BEWAAKT
//
//   1. NA EEN ANTWOORD IN EEN VERLEDEN TIJD STAAT DE TWEELING ERBIJ, met allebei de vormen van
//      HETZELFDE werkwoord en dezelfde persoon, allebei hun signaalwoorden en allebei hun regel.
//   2. EN ALLEEN DAAR. In het presente bestaat de tweeling niet, dus dan staat er niets. Zonder dit
//      controlegeval zou proef 1 ook slagen als het blok overal verschijnt.
//   3. DE TWEE VORMEN ZIJN ECHT VERSCHILLEND. Een blok met twee keer hetzelfde woord legt niets
//      uit, dus dat hoort weg te blijven.
//   4. TWEE KEUZEVRAGEN PER RONDE, op vaste plekken, en nul in een presente-fase.
//   5. HET SIGNAALWOORD BESLIST, NIET DE FASE. Dit is de proef die telt. Staat in een
//      indefinido-fase altijd de indefinido-vorm goed, dan is de vraag te beantwoorden zonder te
//      lezen, en dan meet hij niets. Over tweehonderd trekkingen hoort allebei ruim voor te komen.
//   6. EN DAAROM GAAT DE FASEKAART ERAF. Die noemt de tijd van de fase, en dat is in bijna de helft
//      van de trekkingen het verkeerde antwoord. Bij een gewone vormvraag staat hij er nog wel.
//   7. EEN LIJST SIGNAALWOORDEN. cjSignalen() leest BROK_SIGNAAL; een tweede lijst zou na één
//      aanvulling iets anders zeggen dan de grammaticales.
//   8. EN DE NAKIJKER IS DEZELFDE. Een goed beantwoorde keuzevraag telt mee voor de fase, want het
//      is gewoon een opgave met een andere kop.
const { chromium } = require('playwright');

const U = 'http://localhost:8321/espanol-stefan.html';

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
  await page.fill('input[placeholder="Name"], input[placeholder="Naam"]', 'PwWn' + Date.now());
  await page.click('button:has-text("A2")');
  await page.click('button:has-text("Start")');
  await page.waitForTimeout(900);
  const skip = page.locator('button:has-text("Skip"), button:has-text("Overslaan")');
  if (await skip.count()) await skip.first().click();
  await page.waitForTimeout(600);
  await page.evaluate(() => { S.lang = 'nl'; try { persist(); } catch (e) {} });

  // ---------- 1 tot en met 3: de tweeling ----------
  console.log('\n-- 1 tot en met 3. de tweeling staat erbij, en alleen waar hij bestaat --');
  const tweeling = await page.evaluate(() => {
    const v = VERBOS.filter(function (x) { return x.inf === 'estar'; })[0] || VERBOS[0];
    function plat(h) { return String(h || '').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim(); }
    const heen = cjWanneerHtml(v, 0, 'indefinido');
    const terug = cjWanneerHtml(v, 0, 'imperfecto');
    const nu = cjWanneerHtml(v, 0, 'presente');
    const perf = cjWanneerHtml(v, 0, 'perfecto');
    // allebei de vormen van hetzelfde werkwoord en dezelfde persoon
    const a = conjVorm(v, 0, 'indefinido'), b = conjVorm(v, 0, 'imperfecto');
    const tekst = plat(heen);
    // en allebei de regels uit CONJ_TIEMPOS
    const rI = ct(conjTiempo('indefinido').doet, conjTiempo('indefinido').doetEn);
    const rM = ct(conjTiempo('imperfecto').doet, conjTiempo('imperfecto').doetEn);
    // een werkwoord waarvan de twee vormen toevallig gelijk zijn, hoort geen blok te krijgen
    let gelijk = null;
    VERBOS.forEach(function (x) {
      if (gelijk) return;
      for (let p = 0; p < 6; p++) {
        const q = conjVorm(x, p, 'indefinido'), r = conjVorm(x, p, 'imperfecto');
        if (q && r && stripAcc(norm(q)) === stripAcc(norm(r))) { gelijk = { inf: x.inf, p: p, vorm: q, blok: plat(cjWanneerHtml(x, p, 'indefinido')) }; return; }
      }
    });
    return { inf: v.inf, tekst: tekst, a: a, b: b, heeftA: tekst.indexOf(a) !== -1, heeftB: tekst.indexOf(b) !== -1,
             regelI: tekst.indexOf(rI) !== -1, regelM: tekst.indexOf(rM) !== -1,
             terugLeeg: plat(terug).length, nuLeeg: plat(nu).length, perfLeeg: plat(perf).length,
             sein: cjSignalen('indefinido').map(function (x) { return x.es; }),
             seinM: cjSignalen('imperfecto').map(function (x) { return x.es; }),
             gelijk: gelijk };
  });
  console.log('   ' + tweeling.inf + ': ' + tweeling.a + ' tegenover ' + tweeling.b);
  console.log('   ' + tweeling.tekst.slice(0, 150) + '...');
  ok(tweeling.heeftA && tweeling.heeftB,
    'allebei de vormen van hetzelfde werkwoord staan erin (' + tweeling.a + ', ' + tweeling.b + ')');
  ok(tweeling.regelI && tweeling.regelM, 'en allebei de regels uit CONJ_TIEMPOS');
  ok(tweeling.sein.length >= 3 && tweeling.seinM.length >= 3,
    'met signaalwoorden aan beide kanten (' + tweeling.sein.join(' ') + ' tegenover ' + tweeling.seinM.join(' ') + ')');
  ok(tweeling.terugLeeg > 0, 'en hij werkt ook de andere kant op, vanuit het imperfecto');
  ok(tweeling.nuLeeg === 0 && tweeling.perfLeeg === 0,
    'CONTROLE: in het presente en het perfecto staat er niets, want daar is geen tweeling (' +
      tweeling.nuLeeg + '/' + tweeling.perfLeeg + ')');
  ok(!tweeling.gelijk || tweeling.gelijk.blok === '',
    'CONTROLE: en bij twee vormen die toevallig gelijk zijn ook niet' +
      (tweeling.gelijk ? ' (' + tweeling.gelijk.inf + ', ' + tweeling.gelijk.vorm + ')' : ' (die bestaan niet)'));

  // ---------- 4 tot en met 7: de keuzevraag ----------
  console.log('\n-- 4 tot en met 7. twee keuzevragen per ronde, en het signaalwoord beslist --');
  const keuze = await page.evaluate(() => {
    S.conjKlim = 1; S.conjOpen = conjFaseIdx('indef'); S.conjFase = 'indef';
    conjRonde = { n: 0, lengte: CONJ_RONDE_LEN, goed: 0, streak: 0, besteStreak: 0, beloond: false };
    const plekken = [];
    for (let i = 0; i < CONJ_RONDE_LEN; i++) {
      conjRonde.n = i;
      const o = pickConjugacion();
      if (o && o.keuze) plekken.push(i);
    }
    // het signaalwoord beslist: over veel trekkingen hoort allebei de tijden voor te komen
    const tel = { indefinido: 0, imperfecto: 0 };
    const paren = {};
    conjRonde.n = CJ_KEUZE_OP[0];
    for (let i = 0; i < 200; i++) {
      const o = cjKeuzeOpgave();
      if (!o) continue;
      tel[o.t] = (tel[o.t] || 0) + 1;
      paren[o.keuze.sein] = o.t;
      if (o.keuze.opties.length !== 2) tel.kapot = (tel.kapot || 0) + 1;
    }
    // in een presente-fase bestaat de keuze niet
    S.conjOpen = conjFaseIdx('presente'); S.conjFase = 'presente';
    let inPresente = 0;
    for (let i = 0; i < 40; i++) if (cjKeuzeOpgave()) inPresente++;
    // en de bron van de signaalwoorden is BROK_SIGNAAL zelf
    const uitBrok = BROK_SIGNAAL.map(function (x) { return x.es; }).sort().join('|');
    const uitCj = cjSignalen('indefinido').concat(cjSignalen('imperfecto'))
      .map(function (x) { return x.es; }).sort().join('|');
    return { plekken: plekken, vaste: CJ_KEUZE_OP, tel: tel, paren: paren,
             inPresente: inPresente, uitBrok: uitBrok, uitCj: uitCj };
  });
  console.log('   keuzevragen op plek ' + JSON.stringify(keuze.plekken) + ' van ' + 10);
  console.log('   over 200 trekkingen: ' + JSON.stringify(keuze.tel));
  ok(keuze.plekken.join(',') === keuze.vaste.join(','),
    'twee keuzevragen per ronde, op de afgesproken plekken (' + keuze.plekken.join(',') + ')');
  ok(!keuze.tel.kapot, 'en elke keuzevraag heeft precies twee knoppen');
  ok(keuze.tel.indefinido > 40 && keuze.tel.imperfecto > 40,
    'HET SIGNAALWOORD BESLIST: in een indefinido-fase is het juiste antwoord ook vaak de imperfecto (' +
      keuze.tel.indefinido + ' tegen ' + keuze.tel.imperfecto + ')');
  ok(keuze.paren['ayer'] === 'indefinido' && keuze.paren['siempre'] === 'imperfecto',
    'en elk signaalwoord wijst de goede kant op (ayer -> ' + keuze.paren['ayer'] +
      ', siempre -> ' + keuze.paren['siempre'] + ')');
  ok(keuze.inPresente === 0,
    'CONTROLE: in een presente-fase komt er geen keuzevraag, want daar valt niets te kiezen (' + keuze.inPresente + ')');
  ok(keuze.uitBrok === keuze.uitCj,
    'een lijst signaalwoorden: cjSignalen leest BROK_SIGNAAL');

  // ---------- 6 en 8: het scherm, en de nakijker ----------
  console.log('\n-- 6 en 8. de fasekaart verraadt niets, en de nakijker is dezelfde --');
  const scherm = await page.evaluate(() => {
    S.conjKlim = 1; S.conjOpen = conjFaseIdx('indef'); S.conjFase = 'indef'; S.rvDrill = 1;
    S.conjLaatste = {};
    funView = 'conj'; conjIdx = null; conjRonde = null;
    show('speeltuin', true); renderFun();
    // eerst een gewone vormvraag
    conjRonde = { n: 0, lengte: 10, goed: 0, streak: 0, besteStreak: 0, beloond: false };
    conjIdx = pickConjugacion(); cjMk = null; cjModusOverride = null;
    renderFunConjugador();
    const gewoonKaart = !!document.querySelector('#funCard .card') &&
      (document.getElementById('funCard').innerText || '').indexOf(conjTiempoLabel('indefinido')) !== -1;
    // en dan een keuzevraag
    conjRonde.n = CJ_KEUZE_OP[0];
    conjIdx = cjKeuzeOpgave(); cjMk = null; cjModusOverride = null;
    if (!conjIdx) return { geen: true };
    renderFunConjugador();
    const tekst = document.getElementById('funCard').innerText || '';
    const goedeVorm = conjVorm(conjIdx.verb, conjIdx.p, conjIdx.t);
    const andereTijd = CJ_TWEELING[conjIdx.t];
    const voorScore = (S.conjLaatste[conjFaseNu().id] || []).length;
    // het goede antwoord aanklikken, via dezelfde weg als een gebruiker
    const knoppen = Array.from(document.querySelectorAll('#cjOpties .cjOptie'));
    const juist = knoppen.filter(function (b) { return b.getAttribute('data-v') === goedeVorm; })[0];
    if (juist) juist.click();
    const na = document.getElementById('funCard').innerText || '';
    const naScore = (S.conjLaatste[conjFaseNu().id] || []);
    return {
      sein: conjIdx.keuze.sein, t: conjIdx.t, goedeVorm: goedeVorm,
      gewoonHeeftKaart: gewoonKaart,
      keuzeNoemtFase: tekst.indexOf(conjTiempoLabel(conjIdx.t)) !== -1 ||
                      tekst.indexOf(conjTiempoLabel(andereTijd)) !== -1,
      keuzeHeeftSein: tekst.indexOf(conjIdx.keuze.sein) !== -1,
      knoppen: knoppen.length,
      schuifje: !!document.getElementById('cjModus'),
      naWaarom: na.indexOf(ct(conjIdx.keuze.w, conjIdx.keuze.wEn)) !== -1,
      naTweeling: na.indexOf(conjVorm(conjIdx.verb, conjIdx.p, andereTijd)) !== -1,
      voorScore: voorScore, naScore: naScore
    };
  });
  if (scherm.geen) { fout++; console.log('  ✗ er kwam geen keuzevraag uit cjKeuzeOpgave()'); }
  else {
    console.log('   "' + scherm.sein + ' ___" met ' + scherm.knoppen + ' knoppen, juist: ' + scherm.goedeVorm);
    ok(scherm.gewoonHeeftKaart, 'CONTROLE: bij een gewone vormvraag staat de naam van de tijd er gewoon');
    ok(!scherm.keuzeNoemtFase,
      'bij een keuzevraag staat geen van beide tijdnamen op het scherm, want dat is het antwoord');
    ok(scherm.keuzeHeeftSein, 'het signaalwoord staat er wel (' + scherm.sein + ')');
    ok(scherm.knoppen === 2 && !scherm.schuifje,
      'twee knoppen en geen makkelijk/moeilijk-schuifje (' + scherm.knoppen + ')');
    ok(scherm.naWaarom, 'na het antwoord staat erbij waarom dat signaalwoord die tijd vraagt');
    ok(scherm.naTweeling, 'en de tweeling staat eronder');
    ok(scherm.naScore.length === scherm.voorScore + 1 && scherm.naScore[scherm.naScore.length - 1] === 1,
      'en het telt mee voor de fase, net als elke andere opgave (' +
        scherm.voorScore + ' -> ' + scherm.naScore.length + ')');
  }

  ok(errs.length === 0, 'geen pagina-fouten: ' + (errs.slice(0, 3).join(' | ') || 'geen'));

  await browser.close();
  console.log(fout ? '\n' + fout + ' GEFAALD' : '\nalles goed');
  process.exit(fout ? 1 : 0);
})().catch(function (e) { console.error(e); process.exit(1); });
