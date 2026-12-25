"""Narration scripts for the four mechanism simulations in the study app.

Every line is built only from statements that the app's verification log marks
VERIFIED, CORRECTED or ADDED (the audit IDs in `aud`). `sub` is the on-screen
subtitle; `say` (when present) is the same sentence respelled for the voice.
Run `python3 specs.py` to write specs.json and check every audit ID exists.
"""
import json, pathlib, sys

SIMS = [
 {
  "id": "sim-fever", "ch": "fever",
  "title": "Fever: the body's thermostat",
  "blurb": "Watch pyrogens turn the hypothalamic set point up, the body chase it, and antipyretics turn it back down; then see why hyperthermia is different.",
  "scenes": [
   {"key": "hook", "title": "A rising temperature, cold skin",
    "objective": "Pose the puzzle the simulation answers: why a rising fever feels cold.",
    "labels": ["Rising fever: cold, vasoconstricted skin and shivering", "The answer is the hypothalamic set point"],
    "lines": [
     {"sub": "The thermometer is climbing, yet the skin is cold and the patient shivers.", "aud": ["AUD-79", "AUD-81"]},
     {"sub": "This simulation shows why, using the body's thermostat: the hypothalamic set point.", "aud": ["AUD-79"]},
    ]},
   {"key": "normal", "title": "The normal set point",
    "objective": "Normal core temperature, its daily rhythm, and the adult fever threshold.",
    "labels": ["Core temperature 36.5–37.5 °C", "Lowest about 8 a.m., highest about 4 p.m.", "Fever (adult, oral): above 37.7 °C"],
    "lines": [
     {"sub": "The set point normally holds core temperature between 36.5 and 37.5 °C.",
      "say": "The set point normally holds core temperature between thirty-six point five and thirty-seven point five degrees Celsius.", "aud": ["AUD-01", "AUD-79"]},
     {"sub": "It swings a little each day: lowest around 8 a.m., highest around 4 p.m.",
      "say": "It swings a little each day: lowest around eight a.m., highest around four p.m.", "aud": ["AUD-01"]},
     {"sub": "In adults, an oral temperature above 37.7 °C is fever.",
      "say": "In adults, an oral temperature above thirty-seven point seven degrees is fever.", "aud": ["AUD-03", "AUD-36"]},
    ]},
   {"key": "pyrogen", "title": "Pyrogens turn the thermostat up",
    "objective": "The cytokine-to-PGE2 pathway that raises the set point.",
    "labels": ["Exogenous pyrogen, e.g. endotoxin", "Myeloid and endothelial cells release IL-1, IL-6, TNF", "OVLT endothelium: PGE2 rises", "PGE2 on EP3 receptors, cAMP, higher set point"],
    "lines": [
     {"sub": "Microbial products such as endotoxin act as exogenous pyrogens.",
      "say": "Microbial products such as endotoxin act as exogenous pyrogens.", "aud": ["AUD-81"]},
     {"sub": "They trigger myeloid and endothelial cells to release IL-1, IL-6 and TNF.",
      "say": "They trigger myeloid and endothelial cells to release interleukin one, interleukin six and T N F.", "aud": ["AUD-81"]},
     {"sub": "These cytokines act on the endothelium of the OVLT, a circumventricular organ, and PGE2 rises.",
      "say": "These cytokines act on the endothelium of the O V L T, a circumventricular organ, and P G E two rises.", "aud": ["AUD-81"]},
     {"sub": "PGE2 acts on EP3 receptors; cAMP is released, and the set point goes up.",
      "say": "P G E two acts on E P three receptors. Cyclic A M P is released, and the set point goes up.", "aud": ["AUD-81"]},
    ]},
   {"key": "chase", "title": "The body chases the new set point",
    "objective": "Why vasoconstriction and shivering appear while temperature rises.",
    "labels": ["Set point now above blood temperature", "Vasoconstriction conserves heat: cold skin", "Shivering produces heat", "Temperature rises to the new set point"],
    "lines": [
     {"sub": "Now the blood is cooler than the new set point, so the body works to gain heat.", "aud": ["AUD-81"]},
     {"sub": "Skin vessels constrict to conserve heat, so the skin feels cold.", "aud": ["AUD-81", "AUD-79"]},
     {"sub": "Muscles shiver to produce heat.", "aud": ["AUD-81"]},
     {"sub": "Temperature climbs until the blood reaches the new set point.", "aud": ["AUD-81"]},
    ]},
   {"key": "antipyretic", "title": "Antipyretics turn it back down",
    "objective": "How antipyretics work, what they relieve, and why paracetamol is preferred.",
    "labels": ["Antipyretics inhibit cyclooxygenase: brain PGE2 falls", "Raised set point comes down", "Sweats as the fever breaks (defervescence)", "Peripheral PGE2: myalgia and arthralgia", "Paracetamol preferred: aspirin and NSAIDs affect platelets and the gut"],
    "lines": [
     {"sub": "Antipyretics lower brain PGE2 by inhibiting cyclooxygenase, so the raised set point comes down.",
      "say": "Antipyretics lower brain P G E two by inhibiting cyclo-oxygenase, so the raised set point comes down.", "aud": ["AUD-81", "AUD-36"]},
     {"sub": "As the fever breaks, sweats can follow.", "aud": ["AUD-16"]},
     {"sub": "PGE2 in the tissues causes muscle and joint aches, and antipyretics relieve those too.",
      "say": "P G E two in the tissues causes muscle and joint aches, and antipyretics relieve those too.", "aud": ["AUD-81", "AUD-36"]},
     {"sub": "Paracetamol is preferred, because aspirin and NSAIDs affect platelets and the gut.",
      "say": "Paracetamol is preferred, because aspirin and NSAIDs affect platelets and the gut.", "aud": ["AUD-36", "AUD-37"]},
    ]},
   {"key": "hyper", "title": "Hyperthermia is different",
    "objective": "Separate hyperthermia from fever: no set-point change, no antipyretic response, cool the patient.",
    "labels": ["Set point unchanged, no pyrogens", "Heat exposure or drugs that impair heat loss", "Can be rapidly fatal: antipyretics do not work", "Cool the patient", "Heat stroke: hot, dry skin"],
    "lines": [
     {"sub": "In hyperthermia the set point does not change, and there are no pyrogens.",
      "say": "In hyperthermia the set point does not change, and there are no pyrogens.", "aud": ["AUD-79"]},
     {"sub": "Heat exposure, or drugs that impair heat loss, drive temperature above the set point.", "aud": ["AUD-79"]},
     {"sub": "It can be rapidly fatal, and antipyretics do not work, so cool the patient.", "aud": ["AUD-79"]},
     {"sub": "In heat stroke the skin is hot and dry; in a rising fever it can be cold.", "aud": ["AUD-79"]},
    ]},
   {"key": "take", "title": "Take-home",
    "objective": "One-line rule for the bedside.",
    "labels": ["Fever: set point raised; antipyretics lower it", "Hyperthermia: set point normal; cool the patient"],
    "lines": [
     {"sub": "Fever: the thermostat is turned up, and antipyretics turn it down.", "aud": ["AUD-81", "AUD-36"]},
     {"sub": "Hyperthermia: the thermostat is normal, so cool the patient.", "aud": ["AUD-79"]},
    ]},
  ]},
 {
  "id": "sim-cough", "ch": "cough",
  "title": "Cough: the reflex, step by step",
  "blurb": "Follow one cough from the airway sensors to the brainstem and back: the breath in, the closed glottis, the pressure, the burst. Then the cilia, and the ACE-inhibitor cough.",
  "scenes": [
   {"key": "reflex", "title": "A protective reflex",
    "objective": "What cough is for.",
    "labels": ["Cough is a protective reflex", "Clears secretions and foreign material"],
    "lines": [
     {"sub": "Cough is a protective reflex: it clears secretions and foreign material from the airways.", "aud": ["COU-01"]},
     {"sub": "Here is one cough, step by step.", "aud": []},
    ]},
   {"key": "arc", "title": "Sensors and wiring",
    "objective": "The afferent limb and the brainstem centre.",
    "labels": ["Stimuli in the larynx, carina and bronchi", "Vagus and superior laryngeal nerves", "Brainstem: nucleus tractus solitarius"],
    "lines": [
     {"sub": "Irritant or chemical stimuli in the larynx, the carina and the bronchi set off the reflex.",
      "say": "Irritant or chemical stimuli in the larynx, the carina, and the bronchi set off the reflex.", "aud": ["COU-01"]},
     {"sub": "Impulses travel mainly in the vagus nerve, and the superior laryngeal nerve, to the brainstem.",
      "say": "Impulses travel mainly in the vagus nerve, and the superior laryngeal nerve, to the brainstem.", "aud": ["COU-01"]},
     {"sub": "There, the nucleus tractus solitarius drives the cough sequence.",
      "say": "There, the nucleus tractus solitarius drives the cough sequence.", "aud": ["COU-01"]},
    ]},
   {"key": "inspire", "title": "1. A deep breath in",
    "objective": "Inspiratory phase.",
    "labels": ["About 2.5 L of air breathed in"],
    "lines": [
     {"sub": "First, about 2.5 litres of air are breathed in.",
      "say": "First, about two and a half litres of air are breathed in.", "aud": ["COU-A07"]},
    ]},
   {"key": "compress", "title": "2. Close and compress",
    "objective": "Compressive phase against a closed glottis.",
    "labels": ["Epiglottis and vocal cords close", "Abdominal and internal intercostal muscles contract", "Lung pressure 100 mmHg or more (Harrison's: up to 300)"],
    "lines": [
     {"sub": "The epiglottis and vocal cords close, trapping the air.", "aud": ["COU-A07"]},
     {"sub": "The abdominal and internal intercostal muscles contract hard.", "aud": ["COU-A07"]},
     {"sub": "Pressure in the lungs rises to 100 mmHg or more; Harrison's gives up to 300.",
      "say": "Pressure in the lungs rises to a hundred millimetres of mercury or more. Harrison's gives up to three hundred.", "aud": ["COU-A07"]},
    ]},
   {"key": "burst", "title": "3. The burst",
    "objective": "Expulsive phase.",
    "labels": ["Cords open suddenly", "Air bursts out at very high velocity", "Secretions and foreign material carried out"],
    "lines": [
     {"sub": "Then the cords open suddenly, and air bursts out at very high velocity,", "aud": ["COU-A07"]},
     {"sub": "carrying secretions and foreign material out with it.", "aud": ["COU-01"]},
    ]},
   {"key": "cilia", "title": "Between coughs: the mucociliary escalator",
    "objective": "The airway's continuous clearance system.",
    "labels": ["Mucus traps particles", "About 200 cilia per cell", "10–20 beats a second, towards the pharynx", "Mucus moves a few mm a minute: swallowed or coughed out"],
    "lines": [
     {"sub": "Between coughs, a quieter system keeps working: the mucociliary escalator.",
      "say": "Between coughs, a quieter system keeps working: the mucociliary escalator.", "aud": ["COU-A08"]},
     {"sub": "Airway mucus traps particles.", "aud": ["COU-A08"]},
     {"sub": "About 200 cilia on each cell beat 10 to 20 times a second, towards the pharynx.",
      "say": "About two hundred cilia on each cell beat ten to twenty times a second, towards the pharynx.", "aud": ["COU-A08"]},
     {"sub": "They move the mucus a few millimetres a minute, to be swallowed or coughed out.", "aud": ["COU-A08"]},
    ]},
   {"key": "acei", "title": "When a drug sets it off",
    "objective": "ACE-inhibitor cough: frequency, mechanism and what to do.",
    "labels": ["ACE inhibitor cough: 5–30% of users", "Not dose-related; linked to bradykinin", "Stop the drug in unexplained chronic cough", "No better after a month off: unlikely the cause", "ARBs don't cause cough"],
    "lines": [
     {"sub": "ACE inhibitors cause cough in 5 to 30 percent of users.",
      "say": "Ace inhibitors cause cough in five to thirty percent of users.", "aud": ["COU-A03"]},
     {"sub": "It is not dose-related, and it is linked to bradykinin.",
      "say": "It is not dose-related, and it is linked to bradykinin.", "aud": ["COU-A03"]},
     {"sub": "Stop the drug in anyone with an unexplained chronic cough, whenever it was started.", "aud": ["COU-A03"]},
     {"sub": "If the cough hasn't eased after a month off, the drug is unlikely to be the cause. ARBs don't cause cough.",
      "say": "If the cough hasn't eased after a month off, the drug is unlikely to be the cause. A R Bs don't cause cough.", "aud": ["COU-A03"]},
    ]},
   {"key": "take", "title": "Take-home",
    "objective": "The sequence in one line.",
    "labels": ["Sense, signal, breathe in, close, compress, burst", "Between coughs: the mucociliary escalator"],
    "lines": [
     {"sub": "Sense, signal, breathe in, close, compress, burst.", "aud": ["COU-01", "COU-A07"]},
     {"sub": "And between coughs, the cilia keep the escalator moving.", "say": "And between coughs, the cilia keep the escalator moving.", "aud": ["COU-A08"]},
    ]},
  ]},
 {
  "id": "sim-abd", "ch": "abd",
  "title": "Abdominal pain: why appendicitis pain moves",
  "blurb": "See visceral, parietal and referred pain, then watch appendicitis pain start around the navel and settle in the right iliac fossa.",
  "scenes": [
   {"key": "three", "title": "Three kinds of abdominal pain",
    "objective": "Name the three pain types.",
    "labels": ["Visceral", "Parietal", "Referred", "Appendicitis shows all three"],
    "lines": [
     {"sub": "Abdominal pain comes in three kinds, and appendicitis shows all three.", "aud": ["ABD-A01", "ABD-A02"]},
    ]},
   {"key": "visceral", "title": "Visceral pain",
    "objective": "Features of visceral pain.",
    "labels": ["Stretch, spasm or ischaemia of a hollow organ", "Dull, cramping, poorly localised", "Felt in the midline"],
    "lines": [
     {"sub": "Visceral pain comes from stretch, spasm or ischaemia of a hollow organ.",
      "say": "Visceral pain comes from stretch, spasm, or ischaemia of a hollow organ.", "aud": ["ABD-A01"]},
     {"sub": "It is dull and cramping, poorly localised, and felt in the midline.", "aud": ["ABD-A01"]},
    ]},
   {"key": "parietal", "title": "Parietal pain",
    "objective": "Features of parietal pain.",
    "labels": ["Inflamed peritoneum", "Sharp and well localised", "Worse on movement"],
    "lines": [
     {"sub": "Parietal pain comes from inflamed peritoneum.",
      "say": "Parietal pain comes from inflamed peritoneum.", "aud": ["ABD-A01"]},
     {"sub": "It is sharp, well localised, and worse on movement.", "aud": ["ABD-A01"]},
    ]},
   {"key": "referred", "title": "Referred pain",
    "objective": "The segmental basis of referred pain.",
    "labels": ["Felt at a distant skin area", "Same spinal segments", "Stomach: epigastrium, T7–T9"],
    "lines": [
     {"sub": "Referred pain is felt at a distant skin area supplied by the same spinal segments.", "aud": ["ABD-A01"]},
     {"sub": "The stomach, for example, refers to the epigastrium, through T7 to T9.",
      "say": "The stomach, for example, refers to the epigastrium, through T seven to T nine.", "aud": ["ABD-A01"]},
    ]},
   {"key": "early", "title": "Appendicitis, early",
    "objective": "Why early appendicitis pain is periumbilical, and the symptoms that come with it.",
    "labels": ["Visceral fibres enter the cord at T10–T11", "First pain: aching, periumbilical", "Anorexia, nausea, low fever", "Pain comes before vomiting"],
    "lines": [
     {"sub": "In appendicitis, visceral fibres enter the cord at T10 and T11, so the first pain is aching and periumbilical.",
      "say": "In appendicitis, visceral fibres enter the cord at T ten and T eleven, so the first pain is aching and periumbilical.", "aud": ["ABD-A02"]},
     {"sub": "Anorexia, nausea and a low fever go with it, and the pain comes before vomiting.", "aud": ["ABD-A15"]},
    ]},
   {"key": "late", "title": "Appendicitis, later",
    "objective": "Migration to the right iliac fossa when the parietal peritoneum is inflamed.",
    "labels": ["Parietal peritoneum inflamed", "Pain becomes sharp, localises to the right iliac fossa", "Migration in 50–60% of patients"],
    "lines": [
     {"sub": "When the parietal peritoneum is inflamed, the pain becomes sharp and localises to the right iliac fossa.",
      "say": "When the parietal peritoneum is inflamed, the pain becomes sharp and localises to the right iliac fossa.", "aud": ["ABD-A02"]},
     {"sub": "This migration is seen in 50 to 60 percent of patients.",
      "say": "This migration is seen in fifty to sixty percent of patients.", "aud": ["ABD-A15"]},
    ]},
   {"key": "signs", "title": "The signs that follow",
    "objective": "Bedside signs, and a feature that argues against appendicitis.",
    "labels": ["McBurney's point tenderness, Rovsing's sign, cough test, guarding", "Psoas or obturator sign: retrocaecal or pelvic appendix", "High fever with rigors in the first 24 h: appendicitis unlikely"],
    "lines": [
     {"sub": "Look for McBurney's point tenderness, Rovsing's sign, a positive cough test and guarding.",
      "say": "Look for McBurney's point tenderness, Rovsing's sign, a positive cough test, and guarding.", "aud": ["ABD-A15"]},
     {"sub": "Psoas and obturator signs point to a retrocaecal or pelvic appendix.",
      "say": "Psoas and obturator signs point to a retro-seekal or pelvic appendix.", "aud": ["ABD-A15"]},
     {"sub": "High fever with rigors in the first 24 hours makes appendicitis unlikely.",
      "say": "High fever with rigors in the first twenty-four hours makes appendicitis unlikely.", "aud": ["ABD-A15"]},
    ]},
   {"key": "ddx", "title": "Same place, other causes",
    "objective": "Periumbilical pain has other causes and mimics.",
    "labels": ["Periumbilical: gastroenteritis, small-bowel obstruction", "Elderly: ruptured aortic aneurysm", "Mimics: mesenteric adenitis, Meckel's diverticulitis"],
    "lines": [
     {"sub": "Periumbilical pain is not only appendicitis: think of gastroenteritis, small-bowel obstruction and, in the elderly, a ruptured aortic aneurysm.",
      "say": "Periumbilical pain is not only appendicitis. Think of gastroenteritis, small-bowel obstruction, and, in the elderly, a ruptured aortic aneurysm.", "aud": ["ABD-05"]},
     {"sub": "Mesenteric adenitis and Meckel's diverticulitis can mimic appendicitis.",
      "say": "Mesenteric adenitis and Meckel's diverticulitis can mimic appendicitis.", "aud": ["ABD-05"]},
    ]},
   {"key": "take", "title": "Take-home",
    "objective": "Why the pain moves, in one line.",
    "labels": ["First: visceral pain, around the navel", "Then: parietal pain, right iliac fossa"],
    "lines": [
     {"sub": "The pain moves because its source changes: first visceral pain from the appendix itself, then parietal pain from the inflamed peritoneum.",
      "say": "The pain moves because its source changes: first visceral pain from the appendix itself, then parietal pain from the inflamed peritoneum.", "aud": ["ABD-A01", "ABD-A02"]},
    ]},
  ]},
 {
  "id": "sim-fs", "ch": "fs",
  "title": "Febrile seizure: the first minutes",
  "blurb": "Who has febrile seizures, what a simple one looks like, and a running clock of what to do in the first five minutes and after.",
  "scenes": [
   {"key": "who", "title": "Who has febrile seizures",
    "objective": "Age range and definition.",
    "labels": ["6 months to 5 years; peak 12–18 months", "Temperature 38 °C or more", "No CNS infection or metabolic cause", "No earlier afebrile seizure"],
    "lines": [
     {"sub": "Febrile seizures happen between 6 months and 5 years of age, with a peak at 12 to 18 months.",
      "say": "Febrile seizures happen between six months and five years of age, with a peak at twelve to eighteen months.", "aud": ["FS-01"]},
     {"sub": "By definition, the child has a temperature of 38 °C or more,",
      "say": "By definition, the child has a temperature of thirty-eight degrees or more,", "aud": ["FS-01", "FS-03"]},
     {"sub": "no infection of the nervous system or metabolic cause, and no earlier seizure without fever.", "aud": ["FS-01"]},
    ]},
   {"key": "looks", "title": "What a simple febrile seizure looks like",
    "objective": "The phases of a generalized tonic-clonic seizure.",
    "labels": ["Generalized, usually tonic-clonic", "Loss of consciousness, sometimes a cry, eyes roll up", "Tonic stiffening, then clonic jerks that slow and stop", "Short drowsy period; normal within minutes"],
    "lines": [
     {"sub": "A simple febrile seizure is generalized, usually tonic-clonic.",
      "say": "A simple febrile seizure is generalized, usually tonic-clonic.", "aud": ["FS-04"]},
     {"sub": "It begins with loss of consciousness, sometimes a cry, and upward rolling of the eyes;", "aud": ["FS-04"]},
     {"sub": "then tonic stiffening, and rhythmic clonic jerks that slow and stop.",
      "say": "then tonic stiffening, and rhythmic clonic jerks that slow and stop.", "aud": ["FS-04"]},
     {"sub": "A short drowsy period follows, and the child is back to normal within minutes.", "aud": ["FS-04"]},
    ]},
   {"key": "clock", "title": "The 5-minute mark",
    "objective": "Most convulsions are brief; the five-minute mark decides treatment.",
    "labels": ["Tonic-clonic seizures usually stop within 1–2 minutes", "Beyond 5 minutes: treat as status epilepticus"],
    "lines": [
     {"sub": "Most convulsions are brief: a generalized tonic-clonic seizure usually stops within 1 to 2 minutes.",
      "say": "Most convulsions are brief. A generalized tonic-clonic seizure usually stops within one to two minutes.", "aud": ["FS-02"]},
     {"sub": "But a convulsion going on beyond 5 minutes should be treated as status epilepticus.",
      "say": "But a convulsion going on beyond five minutes should be treated as status epilepticus.", "aud": ["FS-02"]},
    ]},
   {"key": "first5", "title": "Minutes 0 to 5: protect the airway",
    "objective": "First aid and the first five minutes.",
    "labels": ["Side (recovery) position", "Clear an open mouth; gently extend the head", "Nothing in the mouth, not even a finger", "Airway, breathing, circulation; oxygen", "Finger-stick glucose at once", "Bag-valve-mask ready before any benzodiazepine"],
    "lines": [
     {"sub": "Turn the child on to the side, in the recovery position, to protect the airway and prevent injury.", "aud": ["FS-12"]},
     {"sub": "If the mouth is open, clear it, and gently extend the head.", "aud": ["FS-12"]},
     {"sub": "Do not force the mouth open, or put anything, even a finger, into it.", "aud": ["FS-12"]},
     {"sub": "Secure the airway, breathing and circulation, and give oxygen by nasal cannula or mask.",
      "say": "Secure the airway, breathing, and circulation, and give oxygen by nasal cannula or mask.", "aud": ["FS-09", "FS-13"]},
     {"sub": "Check the blood glucose at once with a finger-stick.", "aud": ["FS-11"]},
     {"sub": "And keep a bag-valve-mask at hand before any benzodiazepine is given.",
      "say": "And keep a bag-valve-mask at hand before any benzodiazepine is given.", "aud": ["FS-09"]},
    ]},
   {"key": "at5", "title": "At 5 minutes: treat as status epilepticus",
    "objective": "When and how to give the benzodiazepine, and its main risk.",
    "labels": ["Seizure 5 min or more, or still convulsing on arrival", "Benzodiazepine: at most two doses", "Watch breathing: respiratory depression", "Doses: the Drug doses section"],
    "lines": [
     {"sub": "If the convulsion lasts 5 minutes or more, or the child arrives still convulsing, treat it as status epilepticus.",
      "say": "If the convulsion lasts five minutes or more, or the child arrives still convulsing, treat it as status epilepticus.", "aud": ["FS-06", "FS-02"]},
     {"sub": "Give a benzodiazepine. A second dose may follow if the seizure continues, but no more than two doses.",
      "say": "Give a benzodiazepine. A second dose may follow if the seizure continues, but no more than two doses.", "aud": ["FS-06"]},
     {"sub": "Every benzodiazepine can depress breathing, so watch breathing and support it when needed.",
      "say": "Every benzodiazepine can depress breathing, so watch breathing, and support it when needed.", "aud": ["FS-07"]},
     {"sub": "The doses are in the app's Drug doses section.", "aud": []},
    ]},
   {"key": "second", "title": "Still seizing: second line",
    "objective": "The second-line step and the outlook.",
    "labels": ["5 min after the second benzodiazepine: one second-line IV drug", "Fosphenytoin, valproate or levetiracetam (Nelson)", "Valproate: avoid under 2 years and in liver or mitochondrial disease", "About half stop with a second-line drug", "Persistent seizures: intensive care"],
    "lines": [
     {"sub": "If the seizure continues 5 minutes after the second dose, give one second-line drug intravenously,",
      "say": "If the seizure continues five minutes after the second dose, give one second-line drug intravenously,", "aud": ["FS-21"]},
     {"sub": "such as fosphenytoin, valproate or levetiracetam; valproate is avoided under 2 years and in liver or mitochondrial disease.",
      "say": "such as [fosphenytoin](/fɑsfˈɛnətYn/), valproate, or [levetiracetam](/lˌɛvətIɹˈæsətæm/). Valproate is avoided under two years of age, and in liver or mitochondrial disease.", "aud": ["FS-21"]},
     {"sub": "About half the children stop seizing with a second-line drug; seizures that persist need intensive care.", "aud": ["FS-21"]},
    ]},
   {"key": "take", "title": "Take-home",
    "objective": "The first minutes in one line.",
    "labels": ["First minutes: side, airway, oxygen, glucose", "At 5 minutes: treat as status epilepticus"],
    "lines": [
     {"sub": "In the first minutes: side, airway, oxygen and glucose.", "aud": ["FS-12", "FS-09", "FS-11"]},
     {"sub": "At 5 minutes: treat it as status epilepticus.",
      "say": "At five minutes: treat it as status epilepticus.", "aud": ["FS-02", "FS-06"]},
    ]},
  ]},
]


def main():
    here = pathlib.Path(__file__).parent
    data = json.loads((here / "content.live.json").read_text())
    audit = {a["id"]: a for a in data["audit"]}
    problems = []
    for sim in SIMS:
        for n, sc in enumerate(sim["scenes"], 1):
            sc["n"] = n
            ids = []
            for ln in sc["lines"]:
                for i in ln["aud"]:
                    a = audit.get(i)
                    if a is None:
                        problems.append(f"{sim['id']} scene {n}: unknown audit id {i}")
                    elif a["status"] == "REMOVED":
                        problems.append(f"{sim['id']} scene {n}: {i} is removed")
                    if i not in ids:
                        ids.append(i)
            sc["audit"] = ids
            src, seen = [], set()
            for i in ids:
                for s in audit[i]["src"]:
                    k = json.dumps(s, sort_keys=True)
                    if k not in seen:
                        seen.add(k); src.append(s)
            sc["src"] = src
    out = here / "specs.json"
    out.write_text(json.dumps(SIMS, indent=1, ensure_ascii=False))
    words = {s["id"]: sum(len(l["sub"].split()) for sc in s["scenes"] for l in sc["lines"]) for s in SIMS}
    print("wrote", out, "| words:", words)
    if problems:
        print("\n".join(problems)); sys.exit(1)


if __name__ == "__main__":
    main()
