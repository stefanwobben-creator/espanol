#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nachtwacht 4 dec 2026: fouten verwerken (logs 983f905 tegen 3c99800).

Gegroeide clusters bij Stefan:
  s266 doler   1->2  "me duele mi oido"          -> lidwoord bij lichaamsdelen, niet mi
  gram reflexivo 19->20                           -> zelfde regel: me lavo las manos
  s385 guardar 1->2  "en el nube"                 -> genus: la nube, el problema
  gram genero 35->38
  s437 ocio    0->1  "me gusta a correr las sabados" -> gustar + kale infinitief, los sabados

Ids s670-s676: s652-s661 hebben al dictado-mp3's van avondrun-zinnen die nooit in
index.html landden, en s669 is net door de avondrun afgekeurd. Die blijven vrij.
Gebruik: python3 claude/nachtwacht/2026-12-04.py index.html  (idempotent)
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import nachtpatch as np

def z(id, nl, en, es, alt, uitleg, ue, tag):
    return json.dumps({"id": id, "lvl": 2, "nl": nl, "en": en, "es": es, "alt": alt,
                       "uitleg": uitleg, "ue": ue, "tag": tag}, ensure_ascii=False)

ZINNEN = {
 "a2-8": [
  z("s670", "Ik heb sinds vanochtend rugpijn.", "My back has been hurting since this morning.",
    "Me duele la espalda desde esta mañana.",
    ["me duele la espalda desde esta mañana", "me duele la espalda desde esta manana", "desde esta mañana me duele la espalda"],
    "Bij lichaamsdelen zeg je in het Spaans het lidwoord, niet mijn: me duele LA espalda. Het 'me' vertelt al dat het jouw rug is, dus 'mi espalda' is dubbelop. Dat ging twee keer mis bij me duele el oído.",
    "With body parts Spanish uses the article, not 'my': me duele LA espalda. The 'me' already tells you it is your back, so 'mi espalda' says it twice. This went wrong twice with me duele el oído.",
    "doler"),
  z("s671", "Na de wandeling doen mijn voeten pijn.", "After the walk my feet hurt.",
    "Después del paseo me duelen los pies.",
    ["después del paseo me duelen los pies", "despues del paseo me duelen los pies", "me duelen los pies después del paseo"],
    "Twee dingen: weer het lidwoord (los pies, niet mis pies), en doler werkt als gustar. Het onderwerp is 'los pies', meervoud, dus duelen. Een voet: me duele el pie.",
    "Two things: again the article (los pies, not mis pies), and doler works like gustar. The subject is 'los pies', plural, so duelen. One foot: me duele el pie.",
    "doler"),
  z("s672", "Ik was mijn handen voor het eten.", "I wash my hands before eating.",
    "Me lavo las manos antes de comer.",
    ["me lavo las manos antes de comer", "antes de comer me lavo las manos"],
    "Dezelfde regel bij wederkerende werkwoorden: me lavo LAS manos, me cepillo LOS dientes. 'Me' zegt al wiens handen. En let op: la mano is vrouwelijk, ook al eindigt het op -o.",
    "Same rule with reflexive verbs: me lavo LAS manos, me cepillo LOS dientes. 'Me' already says whose hands. And note: la mano is feminine, even though it ends in -o.",
    "reflexivo"),
 ],
 "b1-15": [
  z("s673", "Ik zet de foto's van de vakantie in de cloud.", "I put the holiday photos in the cloud.",
    "Subo las fotos de las vacaciones a la nube.",
    ["subo las fotos de las vacaciones a la nube", "guardo las fotos de las vacaciones en la nube", "subo las fotos de vacaciones a la nube"],
    "La nube is vrouwelijk, net als de wolk in de lucht: la nube, las nubes. Jij schreef 'el nube'. En la foto is ook vrouwelijk (afkorting van la fotografía), ook al eindigt het op -o.",
    "La nube is feminine, just like the cloud in the sky: la nube, las nubes. You wrote 'el nube'. And la foto is feminine too (short for la fotografía), even though it ends in -o.",
    "genero"),
  z("s674", "Ik heb een probleem met mijn wachtwoord.", "I have a problem with my password.",
    "Tengo un problema con mi contraseña.",
    ["tengo un problema con mi contraseña", "tengo un problema con mi contrasena", "tengo un problema con la contraseña"],
    "Andersom bij el problema: mannelijk, ook al eindigt het op -a. Zo ook el sistema, el programa, el tema. Woorden op -ma uit het Grieks zijn bijna altijd mannelijk. La contraseña is gewoon vrouwelijk.",
    "The other way round with el problema: masculine, even though it ends in -a. Likewise el sistema, el programa, el tema. Words in -ma from Greek are almost always masculine. La contraseña is simply feminine.",
    "genero"),
 ],
 "b1-18": [
  z("s675", "Ik ga graag hardlopen op zaterdag.", "I like going running on Saturdays.",
    "Me gusta correr los sábados.",
    ["me gusta correr los sábados", "me gusta correr los sabados", "los sábados me gusta correr"],
    "Na me gusta komt het werkwoord direct, zonder 'a': me gusta correr, niet me gusta a correr. En dagen zijn mannelijk: el sábado, los sábados. 'Los sábados' betekent ook meteen 'op zaterdag, elke week'.",
    "After me gusta the verb follows directly, without 'a': me gusta correr, not me gusta a correr. And days are masculine: el sábado, los sábados. 'Los sábados' also means 'on Saturdays, every week'.",
    "ocio"),
  z("s676", "Op zondag gaan we graag wandelen in het park.", "On Sundays we like going for a walk in the park.",
    "Los domingos nos gusta salir a pasear por el parque.",
    ["los domingos nos gusta salir a pasear por el parque", "los domingos nos gusta pasear por el parque", "nos gusta salir a pasear por el parque los domingos"],
    "Let op waar de 'a' wél hoort: niet na gustar, maar na salir (salir a pasear, salir a correr), want salir is een beweging ergens naartoe. Me gusta + infinitief, salir a + infinitief.",
    "Notice where the 'a' does belong: not after gustar, but after salir (salir a pasear, salir a correr), because salir is a movement towards something. Me gusta + infinitive, salir a + infinitive.",
    "ocio"),
 ],
}

def nieuweLesKoppelen(src, lesId, nieuwe):
    d = np.extraLees(src)
    les = [l for l in d.get("nieuweLessen", []) if l.get("id") == lesId]
    assert les, "B1-les niet gevonden: " + lesId
    for x in nieuwe:
        if x not in les[0]["sents"]:
            les[0]["sents"].append(x)
    return np.extraSchrijf(src, d)

pad = sys.argv[1] if len(sys.argv) > 1 else "index.html"
src = np.laad(pad)
voor = set(np.ids(src, "SENTENCES"))
for les, rij in ZINNEN.items():
    for t in rij:
        src = np.zinToevoegen(src, "SENTENCES", t)
    ids = [json.loads(t)["id"] for t in rij]
    src = np.lesKoppelen(src, les, ids) if les.startswith("a2-") else nieuweLesKoppelen(src, les, ids)
nieuw = [i for i in np.ids(src, "SENTENCES") if i not in voor]
if nieuw:
    src = np.batchOphogen(src, "a2")
    print("toegevoegd:", ", ".join(nieuw), "| batch nu", np.batchNu(src, "a2"))
else:
    print("stond er al, niets veranderd")
np.keuring(src)
np.bewaar(pad, src)
