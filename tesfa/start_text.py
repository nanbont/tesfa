"""The words on the start pages (home, setup and coach), in the interface language.

The interface language is chosen at the top of the start pages. It only changes what the
user reads. The language of a conversation is still chosen on its own setup page, so a user
can read the app in Croatian and practise an interview in English.
"""

INTERFACE = ["en", "hr", "it"]
SHORT = {"en": "EN", "hr": "HR", "it": "IT"}

START = {
    "en": {
        "ui_label": "Interface language",
        "sub": "ተስፋ means hope · practise the conversation before it happens",
        "live": "● Live AI model", "demo": "Demo mode · no AI model connected",
        "eyebrow": "AI interview coach · voice or text",
        "hero": "Walk in <em>ready</em>.",
        "hero2": "Practise the interview before it happens.",
        "lead": "Paste your CV and the job ad. Tesfa prepares you, plays the interviewer out loud, and gives honest "
                "feedback that quotes your own words and shows which course slide or career guide each tip comes from.",
        "trust": ["🎙️ <b>Voice</b> both ways", "🌍 <b>English, Croatian, Italian</b>", "🔒 CV and audio <b>never saved</b>"],
        "start": "Start practising  →", "ask_coach": "Ask the coach",
        "pv_bar": "Interview · question 2 of 5", "pv_role": "HR manager", "pv_you": "You", "pv_next": "your turn next",
        "pv_quote": "“Tell me about an achievement you are proud of.”",
        "pv_chips": ["Specific details 3 → 5", "Honest and constructive 4/5", "📚 course slide 20"],
        "proof": [["0.84–0.90", "agreement with two human raters on interview scores (weighted kappa)"],
                  ["98%", "of coach questions answered from a correct source, in English, Croatian and Italian"],
                  ["82%", "of answers get exactly the same scores when they are judged three times"],
                  ["~1 s", "for the interviewer's reply"]],
        "proof_note": "Measured on fixed test sets. Method and raw results are in the project repository.",
        "doors": [["Practise a job interview",
                   "Your CV and the job ad turn into a prep sheet and a spoken interview: HR screening, behavioural, "
                   "the five classic questions from the course, or a one-way AI interview.", "Prepare for an interview"],
                  ["Practise any conversation",
                   "Asking for a raise, a first day at work, a difficult client, a talk with your professor: describe it, "
                   "and Tesfa plays the other person.", "Create a scenario"],
                  ["Ask the coach",
                   "“Can I say I am a perfectionist?” Answers come only from the course slides and official career guides, "
                   "with the source shown.", "Ask a question"]],
        "steps4": [["Read the context", "Who is this person, where are you, what else is happening?"],
                   ["Prepare", "Likely questions and what to say, from your CV and the job ad."],
                   ["Practise out loud", "The other person speaks, follows up and stays in role."],
                   ["Improve", "A report card with your own words quoted. Try again and compare."]],
        "foot": "Advice from the course slides and official career guides: Europass, EURES, MIT Career Advising, "
                "the National Careers Service, Purdue OWL and the University of Oxford",
        "conv_lang": "Language of the conversation",
        "back": "← Back", "prepare_me": "Prepare me", "preparing": "Preparing your prep sheet...",
        "int_title": "Prepare for a job interview",
        "int_sub": "Your CV and the job ad are used only in this session. They are never saved.",
        "int_example": "Fill in an example (Lena, junior web developer, in English)",
        "cv": "Your CV (paste the text)", "ad": "The job ad", "which": "Which interview do you want to practise?",
        "about": "about {m} min",
        "desc": {"hr_screening": "A recruiter checks your background, motivation and fit. Short questions, quick answers.",
                 "behavioural": "“Tell me about a time when...” Practise clear stories with a situation, an action and a result.",
                 "classic_questions": "The five classic interview questions from our course slides, each with a hidden goal: "
                                      "five years, an achievement, thinking outside the box, your weakness, and why you.",
                 "one_way_ai": "No human on the other side and no reactions. Each question comes once, and you answer it in one go."},
        "cus_title": "Create your own scenario", "cus_sub": "Describe a real conversation you want to practise.",
        "cus_example": "Fill in an example (asking a professor for more time, in English)",
        "situation": "What is the situation?", "other": "Who will you talk to?", "goal": "What do you want to achieve?",
        "feeling": "How do you feel about it? (optional)", "building": "Building your scenario...",
        "coach_title": "Questions about interviews, CVs and work conversations",
        "coach_sub": "Answers come from {n} passages written from our course slides and official career guides. "
                     "The source is always shown.",
        "coach_lang": "Language of the answer",
        "examples": ["How do I answer “Where do you see yourself in five years?”", "Can I say I am a perfectionist?",
                     "What does STAR mean?", "How do I write a job application letter?", "What is a BATNA?"],
        "ask_here": "Ask about interviews, CVs, letters, negotiation or presentations...",
        "looking": "Looking in the guide...", "you_asked": "You asked",
        "from_sources": "From the course and official guides", "outside": "Outside Tesfa's topics",
        "general": "General advice from the AI · not from the course sources",
        "try_examples": "Try one of the example questions above, or practise an interview.",
        "original": "The passage as written from the source, in English.", "open_source": "Open the source",
    },
    "hr": {
        "ui_label": "Jezik sučelja",
        "sub": "ተስፋ znači nada · vježbaj razgovor prije nego što se dogodi",
        "live": "● AI model je povezan", "demo": "Demo način · AI model nije povezan",
        "eyebrow": "AI trener za razgovore za posao · glasom ili tekstom",
        "hero": "Uđi <em>spreman</em>.",
        "hero2": "Vježbaj razgovor za posao prije nego što se dogodi.",
        "lead": "Zalijepi svoj životopis i oglas za posao. Tesfa te pripremi, naglas vodi razgovor i daje iskrenu povratnu "
                "informaciju koja citira tvoje riječi i pokazuje s kojeg slajda kolegija ili službenog vodiča dolazi svaki savjet.",
        "trust": ["🎙️ <b>Glas</b> u oba smjera", "🌍 <b>Engleski, hrvatski, talijanski</b>",
                  "🔒 Životopis i snimke <b>nikad se ne spremaju</b>"],
        "start": "Počni vježbati  →", "ask_coach": "Pitaj trenera",
        "pv_bar": "Razgovor · pitanje 2 od 5", "pv_role": "HR menadžerica", "pv_you": "Ti", "pv_next": "sljedeći si na redu",
        "pv_quote": "„Opišite postignuće na koje ste ponosni.”",
        "pv_chips": ["Konkretni detalji 3 → 5", "Iskreno i konstruktivno 4/5", "📚 slajd kolegija 20"],
        "proof": [["0,84–0,90", "slaganje s dvoje ljudskih ocjenjivača u ocjenama razgovora (ponderirana kapa)"],
                  ["98%", "pitanja treneru dobije odgovor iz točnog izvora, na engleskom, hrvatskom i talijanskom"],
                  ["82%", "odgovora dobije potpuno iste ocjene kad se ocijene tri puta"],
                  ["~1 s", "do odgovora sugovornika"]],
        "proof_note": "Izmjereno na unaprijed određenim testnim skupovima. Metoda i rezultati nalaze se u repozitoriju projekta.",
        "doors": [["Vježbaj razgovor za posao",
                   "Od životopisa i oglasa nastaju priprema i razgovor naglas: uvodni razgovor s HR-om, bihevioralni intervju, "
                   "pet klasičnih pitanja iz kolegija ili jednosmjerni AI intervju.", "Pripremi se za razgovor"],
                  ["Vježbaj bilo koji razgovor",
                   "Traženje povišice, prvi dan na poslu, nezadovoljan klijent, razgovor s profesorom: opiši situaciju, "
                   "a Tesfa glumi drugu osobu.", "Napravi scenarij"],
                  ["Pitaj trenera",
                   "„Smijem li reći da sam perfekcionist?” Odgovori dolaze samo iz slajdova kolegija i službenih vodiča "
                   "za karijeru, uz prikazan izvor.", "Postavi pitanje"]],
        "steps4": [["Pročitaj kontekst", "Tko je ta osoba, gdje se nalaziš, što se još događa?"],
                   ["Pripremi se", "Vjerojatna pitanja i što reći, prema tvom životopisu i oglasu."],
                   ["Vježbaj naglas", "Druga osoba govori, postavlja dodatna pitanja i ostaje u ulozi."],
                   ["Napreduj", "Izvještaj koji citira tvoje riječi. Pokušaj ponovno i usporedi."]],
        "foot": "Savjeti iz slajdova kolegija i službenih vodiča za karijeru: Europass, EURES, MIT Career Advising, "
                "National Careers Service, Purdue OWL i Sveučilište u Oxfordu",
        "conv_lang": "Jezik razgovora",
        "back": "← Natrag", "prepare_me": "Pripremi me", "preparing": "Pripremam tvoju pripremu...",
        "int_title": "Pripremi se za razgovor za posao",
        "int_sub": "Životopis i oglas koriste se samo u ovoj sesiji. Nikad se ne spremaju.",
        "int_example": "Ispuni primjer (Lena, mlađa web programerka, na engleskom)",
        "cv": "Tvoj životopis (zalijepi tekst)", "ad": "Oglas za posao", "which": "Koji razgovor želiš vježbati?",
        "about": "oko {m} min",
        "desc": {"hr_screening": "Regruter provjerava tvoje iskustvo, motivaciju i uklapanje. Kratka pitanja, brzi odgovori.",
                 "behavioural": "„Opišite situaciju kada...” Vježbaj jasne priče sa situacijom, postupkom i rezultatom.",
                 "classic_questions": "Pet klasičnih pitanja iz slajdova kolegija, svako sa skrivenim ciljem: pet godina, "
                                      "postignuće, razmišljanje izvan okvira, slabost i zašto baš ti.",
                 "one_way_ai": "S druge strane nema čovjeka ni reakcija. Svako pitanje dolazi jednom i odgovaraš u jednom dahu."},
        "cus_title": "Napravi svoj scenarij", "cus_sub": "Opiši stvarni razgovor koji želiš vježbati.",
        "cus_example": "Ispuni primjer (molba profesoru za više vremena, na engleskom)",
        "situation": "Kakva je situacija?", "other": "S kim ćeš razgovarati?", "goal": "Što želiš postići?",
        "feeling": "Kako se osjećaš u vezi s tim? (nije obavezno)", "building": "Gradim tvoj scenarij...",
        "coach_title": "Pitanja o razgovorima za posao, životopisima i razgovorima na poslu",
        "coach_sub": "Odgovori dolaze iz {n} odlomaka napisanih prema slajdovima kolegija i službenim vodičima za karijeru. "
                     "Izvor je uvijek prikazan.",
        "coach_lang": "Jezik odgovora",
        "examples": ["Kako odgovoriti na pitanje „Gdje se vidite za pet godina?”", "Smijem li reći da sam perfekcionist?",
                     "Što znači STAR?", "Kako napisati zamolbu za posao?", "Što je BATNA?"],
        "ask_here": "Pitaj o razgovorima za posao, životopisima, pismima, pregovaranju ili prezentacijama...",
        "looking": "Tražim u vodiču...", "you_asked": "Tvoje pitanje",
        "from_sources": "Iz kolegija i službenih vodiča", "outside": "Izvan Tesfinih tema",
        "general": "Opći savjet AI-ja · nije iz izvora kolegija",
        "try_examples": "Isprobaj neko od primjera iznad ili vježbaj razgovor za posao.",
        "original": "Odlomak onako kako je zapisan prema izvoru, na engleskom.", "open_source": "Otvori izvor",
    },
    "it": {
        "ui_label": "Lingua dell'interfaccia",
        "sub": "ተስፋ significa speranza · esercitati nella conversazione prima che avvenga",
        "live": "● Modello AI collegato", "demo": "Modalità demo · nessun modello AI collegato",
        "eyebrow": "Coach AI per colloqui di lavoro · a voce o per iscritto",
        "hero": "Entra <em>pronto</em>.",
        "hero2": "Esercitati per il colloquio prima che avvenga.",
        "lead": "Incolla il tuo CV e l'annuncio di lavoro. Tesfa ti prepara, conduce il colloquio a voce e ti dà un feedback "
                "onesto che cita le tue parole e mostra da quale slide del corso o guida ufficiale viene ogni consiglio.",
        "trust": ["🎙️ <b>Voce</b> in entrambe le direzioni", "🌍 <b>Inglese, croato, italiano</b>",
                  "🔒 CV e audio <b>mai salvati</b>"],
        "start": "Inizia a esercitarti  →", "ask_coach": "Chiedi al coach",
        "pv_bar": "Colloquio · domanda 2 di 5", "pv_role": "Responsabile HR", "pv_you": "Tu", "pv_next": "tocca a te",
        "pv_quote": "«Mi parli di un risultato di cui è orgoglioso.»",
        "pv_chips": ["Dettagli concreti 3 → 5", "Onesto e costruttivo 4/5", "📚 slide del corso 20"],
        "proof": [["0,84–0,90", "accordo con due valutatori umani sui punteggi dei colloqui (kappa ponderato)"],
                  ["98%", "delle domande al coach riceve risposta da una fonte corretta, in inglese, croato e italiano"],
                  ["82%", "delle risposte riceve esattamente gli stessi punteggi quando viene valutata tre volte"],
                  ["~1 s", "per la risposta dell'interlocutore"]],
        "proof_note": "Misurato su set di test fissati in anticipo. Metodo e risultati si trovano nel repository del progetto.",
        "doors": [["Esercitati per un colloquio",
                   "Dal CV e dall'annuncio nascono una scheda di preparazione e un colloquio a voce: colloquio con HR, "
                   "comportamentale, le cinque domande classiche del corso o un colloquio AI unidirezionale.",
                   "Preparati al colloquio"],
                  ["Esercitati in qualsiasi conversazione",
                   "Chiedere un aumento, il primo giorno di lavoro, un cliente difficile, un colloquio con il professore: "
                   "descrivi la situazione e Tesfa interpreta l'altra persona.", "Crea uno scenario"],
                  ["Chiedi al coach",
                   "«Posso dire che sono perfezionista?» Le risposte vengono solo dalle slide del corso e da guide ufficiali "
                   "per la carriera, con la fonte indicata.", "Fai una domanda"]],
        "steps4": [["Leggi il contesto", "Chi è questa persona, dove sei, cos'altro sta succedendo?"],
                   ["Preparati", "Le domande probabili e cosa dire, in base al tuo CV e all'annuncio."],
                   ["Esercitati a voce", "L'altra persona parla, fa domande di approfondimento e resta nel ruolo."],
                   ["Migliora", "Una pagella che cita le tue parole. Riprova e confronta."]],
        "foot": "Consigli dalle slide del corso e da guide ufficiali per la carriera: Europass, EURES, MIT Career Advising, "
                "National Careers Service, Purdue OWL e Università di Oxford",
        "conv_lang": "Lingua della conversazione",
        "back": "← Indietro", "prepare_me": "Preparami", "preparing": "Preparo la tua scheda di preparazione...",
        "int_title": "Preparati a un colloquio di lavoro",
        "int_sub": "Il CV e l'annuncio vengono usati solo in questa sessione. Non vengono mai salvati.",
        "int_example": "Compila un esempio (Lena, sviluppatrice web junior, in inglese)",
        "cv": "Il tuo CV (incolla il testo)", "ad": "L'annuncio di lavoro", "which": "Quale colloquio vuoi provare?",
        "about": "circa {m} min",
        "desc": {"hr_screening": "Un recruiter verifica esperienza, motivazione e adattamento al ruolo. Domande brevi, risposte rapide.",
                 "behavioural": "«Mi racconti una volta in cui...» Esercitati a raccontare storie chiare con situazione, azione e risultato.",
                 "classic_questions": "Le cinque domande classiche delle slide del corso, ognuna con uno scopo nascosto: "
                                      "cinque anni, un risultato, pensare fuori dagli schemi, il tuo punto debole e perché proprio tu.",
                 "one_way_ai": "Dall'altra parte non c'è nessuno e nessuna reazione. Ogni domanda arriva una volta sola e rispondi tutto d'un fiato."},
        "cus_title": "Crea il tuo scenario", "cus_sub": "Descrivi una conversazione reale in cui vuoi esercitarti.",
        "cus_example": "Compila un esempio (chiedere più tempo a un professore, in inglese)",
        "situation": "Qual è la situazione?", "other": "Con chi parlerai?", "goal": "Cosa vuoi ottenere?",
        "feeling": "Come ti senti al riguardo? (facoltativo)", "building": "Preparo il tuo scenario...",
        "coach_title": "Domande su colloqui, CV e conversazioni di lavoro",
        "coach_sub": "Le risposte vengono da {n} brani scritti a partire dalle slide del corso e da guide ufficiali per la carriera. "
                     "La fonte è sempre indicata.",
        "coach_lang": "Lingua della risposta",
        "examples": ["Come rispondo a «Dove si vede tra cinque anni?»", "Posso dire che sono perfezionista?",
                     "Cosa significa STAR?", "Come scrivo una lettera di candidatura?", "Cos'è la BATNA?"],
        "ask_here": "Chiedi su colloqui, CV, lettere, negoziazione o presentazioni...",
        "looking": "Cerco nella guida...", "you_asked": "La tua domanda",
        "from_sources": "Dal corso e da guide ufficiali", "outside": "Fuori dai temi di Tesfa",
        "general": "Consiglio generale dell'AI · non dalle fonti del corso",
        "try_examples": "Prova una delle domande di esempio qui sopra, oppure esercitati in un colloquio.",
        "original": "Il brano come è stato scritto dalla fonte, in inglese.", "open_source": "Apri la fonte",
    },
}


START["en"].update({
    "stats": ["📚 <b>{n}</b> passages", "🏛️ <b>{s}</b> sources", "🎓 <b>{c}</b> from the course slides", "🌍 English · Hrvatski · Italiano"],
    "tab_ask": "💬 Ask a question", "tab_guide": "📖 Read the guide",
    "areas": {"interviews": ["Interviews and CV", "What employers check, the classic questions, STAR, the CV and LinkedIn."],
              "situations": ["Interview situations", "Online and phone interviews, the first minutes, assessment centres, after the interview."],
              "applications": ["Applications and messages", "Cover letters, emails, LinkedIn profiles, references and job offers."],
              "networking": ["Networking", "Informational interviews, keeping in touch and the elevator pitch."],
              "communication": ["Communication skills", "From the course: verbal and nonverbal communication, negotiation, teamwork, etiquette, presentations."]},
    "area_q": {"interviews": ["How do I answer “Tell me about yourself”?", "Can I say I am a perfectionist?", "What does STAR mean?"],
               "situations": ["How do I prepare for a video interview?", "What should I ask at the end of an interview?", "Should I send a thank-you note?"],
               "applications": ["How do I write a job application letter?", "How should I write an email to a recruiter?", "Who should I ask for a recommendation?"],
               "networking": ["What is an informational interview?", "How do I introduce myself in 30 seconds?", "How do I keep in touch after an event?"],
               "communication": ["What is a BATNA?", "How do I calm my nerves before a presentation?", "What does my body language say in an interview?"]},
    "passages_n": "{n} passages", "examples_for": "Example questions",
    "guide_intro": "Each card is one passage, written from the source named under it. The label says whether the advice is a general rule or depends on the context.",
    "earlier": "Earlier questions in this session ({n})", "can_help": "Tesfa can help with these areas:",
    "person": "Want to talk to a person? Your university's career office can review your CV and practise with you. In the EU, EURES advisers give free job advice: eures.europa.eu. In Rijeka: karijere@uniri.hr.",
    "other_used": "Other passages used ({n})", "source": "Source",
})
START["hr"].update({
    "stats": ["📚 <b>{n}</b> odlomaka", "🏛️ <b>{s}</b> izvora", "🎓 <b>{c}</b> iz slajdova kolegija", "🌍 English · Hrvatski · Italiano"],
    "tab_ask": "💬 Postavi pitanje", "tab_guide": "📖 Čitaj vodič",
    "areas": {"interviews": ["Razgovori za posao i životopis", "Što poslodavci provjeravaju, klasična pitanja, STAR, životopis i LinkedIn."],
              "situations": ["Situacije na razgovoru", "Razgovori preko videa i telefona, prve minute, centri za procjenu, nakon razgovora."],
              "applications": ["Prijave i poruke", "Motivacijska pisma, e-mailovi, LinkedIn profil, preporuke i ponude za posao."],
              "networking": ["Umrežavanje", "Informativni razgovori, održavanje kontakata i kratko predstavljanje."],
              "communication": ["Komunikacijske vještine", "Iz kolegija: verbalna i neverbalna komunikacija, pregovaranje, timski rad, bonton, prezentacije."]},
    "area_q": {"interviews": ["Kako odgovoriti na „Recite mi nešto o sebi”?", "Smijem li reći da sam perfekcionist?", "Što znači STAR?"],
               "situations": ["Kako se pripremiti za razgovor preko videa?", "Što pitati na kraju razgovora?", "Trebam li poslati zahvalu nakon razgovora?"],
               "applications": ["Kako napisati zamolbu za posao?", "Kako napisati e-mail regruteru?", "Koga zamoliti za preporuku?"],
               "networking": ["Što je informativni razgovor?", "Kako se predstaviti u 30 sekundi?", "Kako ostati u kontaktu nakon događaja?"],
               "communication": ["Što je BATNA?", "Kako smiriti tremu prije prezentacije?", "Što govori moj govor tijela na razgovoru?"]},
    "passages_n": "{n} odlomaka", "examples_for": "Primjeri pitanja",
    "guide_intro": "Svaka kartica je jedan odlomak, napisan prema izvoru navedenom ispod. Oznaka kaže je li savjet opće pravilo ili ovisi o kontekstu.",
    "earlier": "Ranija pitanja u ovoj sesiji ({n})", "can_help": "Tesfa može pomoći u ovim područjima:",
    "person": "Želiš razgovarati s osobom? Ured za karijere tvog sveučilišta može pregledati tvoj životopis i vježbati s tobom. U EU-u savjetnici EURES-a besplatno savjetuju o poslu: eures.europa.eu. U Rijeci: karijere@uniri.hr.",
    "other_used": "Ostali korišteni odlomci ({n})", "source": "Izvor",
})
START["it"].update({
    "stats": ["📚 <b>{n}</b> brani", "🏛️ <b>{s}</b> fonti", "🎓 <b>{c}</b> dalle slide del corso", "🌍 English · Hrvatski · Italiano"],
    "tab_ask": "💬 Fai una domanda", "tab_guide": "📖 Leggi la guida",
    "areas": {"interviews": ["Colloqui e CV", "Cosa verificano i datori di lavoro, le domande classiche, STAR, il CV e LinkedIn."],
              "situations": ["Situazioni di colloquio", "Colloqui video e telefonici, i primi minuti, assessment center, dopo il colloquio."],
              "applications": ["Candidature e messaggi", "Lettere di presentazione, e-mail, profilo LinkedIn, referenze e offerte di lavoro."],
              "networking": ["Networking", "Colloqui informativi, mantenere i contatti e l'elevator pitch."],
              "communication": ["Competenze comunicative", "Dal corso: comunicazione verbale e non verbale, negoziazione, lavoro di squadra, galateo, presentazioni."]},
    "area_q": {"interviews": ["Come rispondo a «Mi parli di sé»?", "Posso dire che sono perfezionista?", "Cosa significa STAR?"],
               "situations": ["Come mi preparo a un colloquio video?", "Cosa chiedo alla fine del colloquio?", "Devo mandare un ringraziamento dopo il colloquio?"],
               "applications": ["Come scrivo una lettera di candidatura?", "Come scrivo un'e-mail a un recruiter?", "A chi chiedo una lettera di referenze?"],
               "networking": ["Cos'è un colloquio informativo?", "Come mi presento in 30 secondi?", "Come resto in contatto dopo un evento?"],
               "communication": ["Cos'è la BATNA?", "Come gestisco l'ansia prima di una presentazione?", "Cosa dice il mio linguaggio del corpo al colloquio?"]},
    "passages_n": "{n} brani", "examples_for": "Esempi di domande",
    "guide_intro": "Ogni scheda è un brano, scritto a partire dalla fonte indicata sotto. L'etichetta dice se il consiglio è una regola generale o dipende dal contesto.",
    "earlier": "Domande precedenti in questa sessione ({n})", "can_help": "Tesfa può aiutarti in queste aree:",
    "person": "Vuoi parlare con una persona? L'ufficio carriere della tua università può rivedere il tuo CV ed esercitarsi con te. Nell'UE i consulenti EURES danno consigli gratuiti sul lavoro: eures.europa.eu. A Fiume: karijere@uniri.hr.",
    "other_used": "Altri brani usati ({n})", "source": "Fonte",
})


def s(lang: str | None, key: str, **values):
    """A start-page text in the interface language. A missing text falls back to English and never raises."""
    text = START.get(lang or "en", {}).get(key) or START["en"].get(key, "")
    if values and isinstance(text, str):
        try:
            return text.format(**values)
        except (KeyError, IndexError, ValueError):
            return text
    return text
