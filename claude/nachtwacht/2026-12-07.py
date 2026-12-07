#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nachtwacht 7 dec 2026: foutenverwerking les b1-21 "La vida en familia".

Input: tools/logs-latest.json (snapshot a823a0d, dagdoel 6 dec 02:53Z) tegen 681b033.
Gegroeid cluster: woord-tag "familie" (allemaal woorden van b1-21):
  w449 la obligación      count 1 -> 3, goed 0
  w450 el apoyo           count 1 -> 3, goed 0
  w452 la reunión familiar  nieuw, goed 0
  w453 el conflicto familiar nieuw, goed 0
Geen enkele oefenzin in de app gebruikte obligación, apoyo of conflicto; de woorden
stonden alleen als kaartje in de les. Vier zinnen geven ze een context.
Ids s705-s708: hoogste bestaande is s704; s669-s678 en s687-s696 zijn door de avondrun
beloofd en hebben al mp3's (maar staan niet in index.html), die blijven dus vrij.

B1-lessen staan in EXTRA_CONTENT.nieuweLessen; EXTRA_CONTENT.lessen wordt in
pasExtraContentToe() toegepast VOOR de nieuwe lessen erbij komen, dus lesKoppelen()
zou hier niets doen. Daarom gaat de koppeling direct in nieuweLessen[b1-21].sents.
Idempotent: tweede keer draaien verandert niets.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "..", "tools"))
sys.path.insert(0, "tools")
import nachtpatch as np

PAD = sys.argv[1] if len(sys.argv) > 1 else "index.html"
src = np.laad(PAD)

ZINNEN = [
 '{"id":"s705","lvl":2,"nl":"Voor mij is het geen verplichting om mijn ouders te helpen.","en":"For me it is not an obligation to help my parents.","es":"Para mí no es una obligación ayudar a mis padres.","alt":["para mí no es una obligación ayudar a mis padres","para mi no es una obligacion ayudar a mis padres","ayudar a mis padres no es una obligación para mí"],"uitleg":"Obligación is vrouwelijk, zoals elk woord op -ción: una obligación. Na \'es una obligación\' volgt direct de infinitief (ayudar), zonder \'de\' of \'para\'.","ue":"Obligación is feminine, like every word ending in -ción: una obligación. After \'es una obligación\' the infinitive (ayudar) follows directly, without \'de\' or \'para\'.","tag":"familie"}',
 '{"id":"s706","lvl":2,"nl":"Mijn zus geeft me altijd veel steun.","en":"My sister always gives me a lot of support.","es":"Mi hermana siempre me da mucho apoyo.","alt":["mi hermana siempre me da mucho apoyo","mi hermana me da siempre mucho apoyo","mi hermana siempre me da mucho apoyo a mí"],"uitleg":"Apoyo is mannelijk (el apoyo), dus mucho en niet mucha. Het komt van het werkwoord apoyar (steunen); \'me da\' betekent \'geeft mij\'.","ue":"Apoyo is masculine (el apoyo), so mucho and not mucha. It comes from the verb apoyar (to support); \'me da\' means \'gives me\'.","tag":"familie"}',
 '{"id":"s707","lvl":2,"nl":"Op de familiebijeenkomst zie ik al mijn neven en nichten.","en":"At the family gathering I see all my cousins.","es":"En la reunión familiar veo a todos mis primos.","alt":["en la reunión familiar veo a todos mis primos","en la reunion familiar veo a todos mis primos","veo a todos mis primos en la reunión familiar"],"uitleg":"Reunión is vrouwelijk (la reunión), en het bijvoeglijk naamwoord familiar komt erachter. Voor personen als lijdend voorwerp zet je de persoonlijke \'a\': veo a mis primos.","ue":"Reunión is feminine (la reunión), and the adjective familiar comes after it. Before people as direct object you use the personal \'a\': veo a mis primos.","tag":"familie"}',
 '{"id":"s708","lvl":2,"nl":"Een familieruzie los je op door met elkaar te praten.","en":"You solve a family conflict by talking to each other.","es":"Un conflicto familiar se resuelve hablando.","alt":["un conflicto familiar se resuelve hablando","un conflicto familiar se resuelve hablando entre todos","un conflicto familiar se soluciona hablando"],"uitleg":"Conflicto is mannelijk: un conflicto familiar. \'Se resuelve\' is de onpersoonlijke se (je lost op), en het gerundio hablando zegt hoe: door te praten. Resolver is onregelmatig: o wordt ue.","ue":"Conflicto is masculine: un conflicto familiar. \'Se resuelve\' is the impersonal se (one solves), and the gerundio hablando says how: by talking. Resolver is irregular: o becomes ue.","tag":"familie"}',
]
NIEUW = ["s705", "s706", "s707", "s708"]

voor = src
for z in ZINNEN:
    src = np.zinToevoegen(src, "SENTENCES", z)

d = np.extraLees(src)
les = [l for l in d["nieuweLessen"] if l.get("id") == "b1-21"]
assert len(les) == 1, "les b1-21 niet (eenduidig) gevonden in nieuweLessen"
for x in NIEUW:
    if x not in les[0]["sents"]:
        les[0]["sents"].append(x)
src = np.extraSchrijf(src, d)

if src == voor:
    print("stond er al, niets veranderd")
else:
    src = np.batchOphogen(src, "a2")
    np.keuring(src)
    np.bewaar(PAD, src)
    print("toegevoegd: " + ", ".join(NIEUW) + " bij b1-21; batch a2 -> " + np.batchNu(src, "a2"))
