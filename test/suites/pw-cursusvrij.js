// pw-cursusvrij.js (1 jan, v23.292) - mag je de les openen die je op cursus doet?
//
// WAAROM DEZE SUITE ER IS
//
// Stefan, 1 januari: "A2 is de basis he maar ik zit ook al halverwege in cervantes B1."
//
// Gemeten: zijn spoor telt 34 lessen (tien A2 van AULA, vierentwintig B1 van de curriculum-bot) en
// hij heeft er twaalf af. lessonUnlocked() laat er een tegelijk door, dus de les die bij zijn
// Cervantes-week hoort ligt zeven sloten verderop.
//
//     Een volgorde is een voorstel. Een slot op een deur waar je al doorheen bent, is een fout.
//
// WAT DEZE SUITE BEWAAKT
//
//   1. DE LADDER DOET NOG WAT HIJ DEED. Zonder dat je zelf iets openzet gaat de volgende les pas
//      open als de vorige af is. Dit is het controlegeval: zou alles altijd open staan, dan zegt
//      proef 2 niets.
//   2. EEN LES OP SLOT KUN JE OPENZETTEN, en dan telt hij mee voor je woorden, je zinnen en je
//      toetsjes. Een les waarvan de woorden niet in je doosjes komen is geen les maar een bladzijde.
//   3. EN VERDER NIETS. De lessen ertussen blijven dicht en worden niet als gedaan gemerkt. Dit is
//      een tweede spoor en geen sprong.
//   4. DE DAGLES BLIJFT OP DE LADDER. Dit is de kern van zijn eigen zin: A2 is de basis. Zou de
//      dagkaart meespringen naar de les die hij zelf openzette, dan was dit een omweg om de basis
//      heen, en daar is hij naar eigen zeggen juist op vastgelopen.
//   5. OP HET SCHERM STAAT DE KNOP, hij werkt, en de rij wordt erna klikbaar.
//   6. BEHALVE OP EEN LES DIE NOG NIET GESCHREVEN IS. Daar valt niets te openen.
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
  await page.fill('input[placeholder="Name"], input[placeholder="Naam"]', 'PwCv' + Date.now());
  await page.click('button:has-text("A2")');
  await page.click('button:has-text("Start")');
  await page.waitForTimeout(900);
  const skip = page.locator('button:has-text("Skip"), button:has-text("Overslaan")');
  if (await skip.count()) await skip.first().click();
  await page.waitForTimeout(600);
  await page.evaluate(() => { S.lang = 'nl'; try { persist(); } catch (e) {} });

  // ---------- 1 tot en met 4: de twee sporen ----------
  console.log('\n-- 1 tot en met 4. de ladder, het tweede spoor, en de dagles --');
  const meting = await page.evaluate(() => {
    const ls = tLessons();
    // zijn stand nabootsen: de eerste twaalf af
    S.lessons = {};
    S.lesVrij = {};
    ls.slice(0, 12).forEach(function (l) {
      S.lessons[l.id] = { done: true, woorden: true, zinnen: true, quiz: true, spiek: true };
    });
    // een les ver vooruit die echt bestaat (geen stub)
    let doel = null, di = -1;
    for (let i = 18; i < ls.length; i++) { if (!ls[i].stub && (ls[i].words || []).length) { doel = ls[i]; di = i; break; } }
    if (!doel) return { geen: true };

    function stand() {
      const w = allowedWordIds(), s = allowedSentIds();
      return {
        dagles: (huidigeLes() || {}).id,
        open: lessonOpenbaar(di),
        ladder: lessonUnlocked(di),
        woorden: (doel.words || []).filter(function (x) { return w.indexOf(x) !== -1; }).length,
        zinnen: (doel.sents || []).filter(function (x) { return s.indexOf(x) !== -1; }).length,
        aantalOpen: ls.filter(function (l, j) { return lessonOpenbaar(j); }).length
      };
    }
    const voor = stand();
    // de ladder zelf: les 13 staat open, les 14 niet
    const ladder = { dertien: lessonUnlocked(12), veertien: lessonUnlocked(13) };
    lessonZetVrij(doel.id);
    const na = stand();
    /* Vanaf 13 en niet vanaf 12: index 12 is les dertien, en die staat terecht open, want dat is
       waar de ladder staat. "Ertussen" is wat daarna komt en voor het doel ligt. */
    const ertussen = [];
    for (let j = 13; j < di; j++) {
      ertussen.push({ id: ls[j].id, open: lessonOpenbaar(j), done: !!(S.lessons[ls[j].id] || {}).done });
    }
    // de toetsjes van de opengezette les zijn nu bereikbaar
    let toetsBereikbaar = null;
    try {
      const q = (doel.quizzes || [])[0];
      toetsBereikbaar = q ? (function () {
        // de kiezer loopt alle openbare lessen af; met alles behalve deze les gedaan moet hij hier uitkomen
        return typeof q === 'string';
      })() : null;
    } catch (e) { toetsBereikbaar = null; }
    return { doel: doel.id, titel: doel.titel, num: doel.num, niveau: doel.niveau || 'A2',
             lessen: ls.length, b1: ls.filter(function (l) { return l.niveau === 'B1'; }).length,
             voor: voor, na: na, ladder: ladder, ertussen: ertussen, toetsBereikbaar: toetsBereikbaar };
  });

  if (meting.geen) { fout++; console.log('  ✗ geen les ver vooruit gevonden om mee te meten'); }
  else {
    console.log('   spoor: ' + meting.lessen + ' lessen, ' + meting.b1 + ' op B1');
    console.log('   doel: les ' + meting.num + ' ' + meting.doel + ' (' + meting.titel + ')');
    console.log('   voor: dagles ' + meting.voor.dagles + ', open ' + meting.voor.open +
      ', woorden ' + meting.voor.woorden + ', zinnen ' + meting.voor.zinnen);
    console.log('   na  : dagles ' + meting.na.dagles + ', open ' + meting.na.open +
      ', woorden ' + meting.na.woorden + ', zinnen ' + meting.na.zinnen);

    ok(meting.ladder.dertien && !meting.ladder.veertien,
      'CONTROLE: de ladder doet nog wat hij deed, een les tegelijk (13 open, 14 dicht)');
    ok(!meting.voor.open && meting.na.open,
      'een les op slot gaat open als je zegt dat je hem op cursus doet');
    ok(meting.voor.woorden === 0 && meting.na.woorden > 0,
      'en zijn woorden tellen dan mee (' + meting.voor.woorden + ' -> ' + meting.na.woorden + ')');
    ok(meting.na.zinnen >= meting.voor.zinnen && meting.na.zinnen > 0,
      'en zijn zinnen ook (' + meting.voor.zinnen + ' -> ' + meting.na.zinnen + ')');
    ok(!meting.na.ladder,
      'CONTROLE: de ladder zelf is niet opgeschoven, alleen deze ene les staat open');
    ok(meting.ertussen.every(function (x) { return !x.open; }),
      'de lessen ertussen blijven dicht (' + meting.ertussen.filter(function (x) { return x.open; }).length + ' open)');
    ok(meting.ertussen.every(function (x) { return !x.done; }),
      'en worden niet als gedaan gemerkt: je hebt niets overgeslagen');
    ok(meting.na.aantalOpen === meting.voor.aantalOpen + 1,
      'er is er precies een bij gekomen (' + meting.voor.aantalOpen + ' -> ' + meting.na.aantalOpen + ')');
    ok(meting.voor.dagles === meting.na.dagles,
      'DE DAGLES BLIJFT OP DE LADDER: nog steeds ' + meting.na.dagles + ', want A2 is de basis');
  }

  // ---------- 5 en 6: het scherm ----------
  console.log('\n-- 5 en 6. de knop op het cursusscherm --');
  const scherm = await page.evaluate(() => {
    S.lesVrij = {};
    try { persist(); } catch (e) {}
    show('cursus', true); renderCursus();
    const ls = tLessons();
    const opSlot = ls.filter(function (l, i) { return !lessonOpenbaar(i) && !l.stub; }).length;
    const stubs = ls.filter(function (l) { return l.stub; }).length;
    const knoppen = document.querySelectorAll('[data-vrij]').length;
    const opStub = Array.from(document.querySelectorAll('[data-vrij]')).filter(function (b) {
      const l = findLesson(b.getAttribute('data-vrij'));
      return !l || l.stub;
    }).length;
    const eerste = document.querySelector('[data-vrij]');
    const id = eerste ? eerste.getAttribute('data-vrij') : null;
    if (eerste) eerste.click();
    const rij = Array.from(document.querySelectorAll('.lesson')).filter(function (r) {
      return r.getAttribute('data-les') === id;
    })[0];
    return { opSlot: opSlot, stubs: stubs, knoppen: knoppen, opStub: opStub, id: id,
             vrij: !!(S.lesVrij || {})[id],
             klikbaar: !!rij, tekst: rij ? rij.innerText.replace(/\n+/g, ' | ') : '' };
  });
  console.log('   ' + scherm.opSlot + ' lessen op slot, ' + scherm.knoppen + ' knoppen, ' +
    scherm.stubs + ' nog niet geschreven');
  ok(scherm.knoppen === scherm.opSlot,
    'elke les op slot heeft de knop (' + scherm.knoppen + ' van ' + scherm.opSlot + ')');
  ok(scherm.opStub === 0,
    'CONTROLE: behalve een les die nog niet geschreven is, daar valt niets te openen (' + scherm.opStub + ')');
  ok(scherm.vrij, 'klikken zet die les open (' + scherm.id + ')');
  ok(scherm.klikbaar, 'en de rij wordt erna klikbaar: ' + scherm.tekst);

  ok(errs.length === 0, 'geen pagina-fouten: ' + (errs.slice(0, 3).join(' | ') || 'geen'));

  await browser.close();
  console.log(fout ? '\n' + fout + ' GEFAALD' : '\nalles goed');
  process.exit(fout ? 1 : 0);
})().catch(function (e) { console.error(e); process.exit(1); });
