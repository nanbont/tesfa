"""The words on the screen during a conversation, in the language of the conversation.

The start pages follow the interface language (start_text.py). From the prep sheet to the
report card, the labels follow the conversation, so a Croatian or Italian practice is in one
language from start to end. A missing text falls back to English.
"""

TEXT = {
    "en": {
        "tap_to_hear": "Tap to hear {name}",
        "press_to_answer": "Press to answer",
        "time_left": "left for this answer",
        "time_up": "Time is up. Finish your sentence and send your answer.",
        "mic_blocked": "Tesfa cannot use your microphone. Allow it in the browser, or type your answer.",
        "steps": ["Your details", "Prep sheet", "Interview", "Report card"],
        "prep_sub": "Before you talk to {name}: read the context, then the plan.",
        "enter": "Enter the room with {name}  →",
        "enter_long": "Enter the interview room with {name}  →",
        "who": "👤 Who is this person?", "where": "📍 Where are you?", "what_else": "⚡ What else is happening?",
        "likely": "❓ What they will probably ask", "say": "✅ What to say",
        "watch": "⚠️ Watch out for", "prepare": "🛠️ How to prepare",
        "guides": "📚 From the course and official guides", "change": "← Change",
        "general_rule": "General rule", "depends": "Depends on context", "read_more": "Read more",
        "finished": "Interview finished", "question_of": "Question {asked} · up to {most}", "attempt": "attempt {n}",
        "speaking": "🔊 speaking", "done": "✓ finished", "waiting": "⏸ waiting for you",
        "your_turn": "Your turn: press the mic, or type below", "listening": "Listening", "you": "You",
        "mic_ready": "mic ready", "type_answers": "type your answers", "recording": "🔴 recording",
        "caption": "Live caption · {name}", "about_to_speak": "{name} is about to speak...",
        "browser_voice": "🔊 {name} is speaking with your browser's voice{why}.",
        "busy": " (the AI voice is busy right now)",
        "replay": "🔊 {name} is speaking · press play to hear it again",
        "done_msg": "{name} has finished the interview. Your report card is ready.",
        "see_report": "See my report card  →", "end_now": "End and get my report card",
        "scored_on": "You are scored on", "transcript": "Transcript · newest first",
        "sending": "Sending...", "thinking": "{name} is thinking...",
        "not_heard": "I could not hear that recording. Please record again, or type your answer.",
        "no_words": "I could not hear any words. Please record again, a bit closer to the mic.",
        "not_sent": "Your last answer was not sent yet: “{answer}”", "send_again": "Send it again",
        "type_here": "...or type your answer",
        "report_sub": "Report card · attempt {n}", "early_note": "You ended the interview early, so this report card is based only on the answers you gave ({n}). That is fine for practice; finish the whole interview for a fuller picture.", "same": "= same", "same_last": "= same as last time",
        "vs_last": "{d:.1f} vs last time", "even": "Even across all criteria: <b>{s}/5</b> each.",
        "summary": "Strongest: <b>{best}</b> ({bs}/5). Work on next: <b>{worst}</b> ({ws}/5). The tip for it is below.",
        "out_of_5": "out of 5", "rubric_note": "Fixed rubric, 1 to 5.", "grey": "Grey shows your last attempt.",
        "not_scored": "Grammar, accent and fluency are not scored.",
        "what_change": "What to change, in your own words", "you_said": "You said: “{q}”",
        "not_found": "(not found in your answers)", "based_on": "📚 Based on: {src}",
        "phrases": "💬 Phrases you can use next time", "try_again": "Try again and compare",
        "back_prep": "Back to the prep sheet", "new_practice": "New practice",
        "progress": "My progress",
        "rounds": "{n} practice round{s}, average score per round (out of 5)",
    },
    "hr": {
        "tap_to_hear": "Dodirni i poslušaj ({name})",
        "press_to_answer": "Pritisni za odgovor",
        "time_left": "preostalo za ovaj odgovor",
        "time_up": "Vrijeme je isteklo. Završi rečenicu i pošalji odgovor.",
        "mic_blocked": "Tesfa ne može koristiti tvoj mikrofon. Dopusti ga u pregledniku ili upiši odgovor.",
        "steps": ["Tvoji podaci", "Priprema", "Razgovor", "Izvještaj"],
        "prep_sub": "Prije razgovora najprije pročitaj kontekst, a zatim plan.",
        "enter": "Uđi u razgovor  →", "enter_long": "Započni razgovor  →",
        "who": "👤 Tko je ta osoba?", "where": "📍 Gdje se nalaziš?", "what_else": "⚡ Što se još događa?",
        "likely": "❓ Što će te vjerojatno pitati", "say": "✅ Što reći",
        "watch": "⚠️ Pazi na", "prepare": "🛠️ Kako se pripremiti",
        "guides": "📚 Iz kolegija i službenih vodiča", "change": "← Promijeni",
        "general_rule": "Opće pravilo", "depends": "Ovisi o kontekstu", "read_more": "Pročitaj više",
        "finished": "Razgovor je završen", "question_of": "Pitanje {asked} · najviše {most}", "attempt": "pokušaj {n}",
        "speaking": "🔊 govori", "done": "✓ završeno", "waiting": "⏸ čeka tvoj odgovor",
        "your_turn": "Tvoj red: pritisni mikrofon ili piši ispod", "listening": "Sluša", "you": "Ti",
        "mic_ready": "mikrofon je spreman", "type_answers": "upiši odgovore", "recording": "🔴 snimanje",
        "caption": "Titlovi uživo · {name}", "about_to_speak": "{name} upravo počinje govoriti...",
        "browser_voice": "🔊 {name} govori glasom tvog preglednika{why}.",
        "busy": " (AI glas je trenutno zauzet)",
        "replay": "🔊 {name} govori · pritisni play za ponovno slušanje",
        "done_msg": "Razgovor je završen. Tvoj izvještaj je spreman.",
        "see_report": "Pogledaj izvještaj  →", "end_now": "Završi i pogledaj izvještaj",
        "scored_on": "Ocjenjuje se", "transcript": "Transkript · najnovije prvo",
        "sending": "Šaljem...", "thinking": "{name} razmišlja...",
        "not_heard": "Snimka se nije čula. Snimi ponovno ili upiši odgovor.",
        "no_words": "Nisu prepoznate riječi. Snimi ponovno, malo bliže mikrofonu.",
        "not_sent": "Tvoj zadnji odgovor još nije poslan: “{answer}”", "send_again": "Pošalji ponovno",
        "type_here": "...ili upiši odgovor",
        "report_sub": "Izvještaj · pokušaj {n}", "early_note": "Razgovor ste završili ranije, pa se ovaj izvještaj temelji samo na vašim odgovorima (broj odgovora: {n}). To je u redu za vježbu; za potpuniju sliku završite cijeli razgovor.", "same": "= isto", "same_last": "= isto kao prošli put",
        "vs_last": "{d:.1f} u odnosu na prošli put", "even": "Jednako u svim kriterijima: <b>{s}/5</b>.",
        "summary": "Najjače: <b>{best}</b> ({bs}/5). Sljedeće za poboljšati: <b>{worst}</b> ({ws}/5). Savjet je ispod.",
        "out_of_5": "od 5", "rubric_note": "Stalni kriteriji, od 1 do 5.", "grey": "Sivo je tvoj prošli pokušaj.",
        "not_scored": "Gramatika, naglasak i tečnost se ne ocjenjuju.",
        "what_change": "Što promijeniti, tvojim riječima", "you_said": "Tvoje riječi: “{q}”",
        "not_found": "(nije pronađeno u tvojim odgovorima)", "based_on": "📚 Izvor: {src}",
        "phrases": "💬 Rečenice za sljedeći put", "try_again": "Pokušaj ponovno i usporedi",
        "back_prep": "Natrag na pripremu", "new_practice": "Nova vježba",
        "progress": "Moj napredak",
        "rounds": "Broj vježbi: {n}, prosječna ocjena po vježbi (od 5)",
    },
    "it": {
        "tap_to_hear": "Tocca per ascoltare {name}",
        "press_to_answer": "Premi per rispondere",
        "time_left": "rimasti per questa risposta",
        "time_up": "Il tempo è scaduto. Finisci la frase e invia la risposta.",
        "mic_blocked": "Tesfa non può usare il tuo microfono. Consentilo nel browser o scrivi la risposta.",
        "steps": ["I tuoi dati", "Preparazione", "Colloquio", "Valutazione"],
        "prep_sub": "Prima di parlare con {name}: leggi il contesto, poi il piano.",
        "enter": "Entra nella stanza con {name}  →", "enter_long": "Inizia il colloquio con {name}  →",
        "who": "👤 Chi è questa persona?", "where": "📍 Dove ti trovi?", "what_else": "⚡ Cos'altro sta succedendo?",
        "likely": "❓ Cosa ti chiederanno probabilmente", "say": "✅ Cosa dire",
        "watch": "⚠️ Attenzione a", "prepare": "🛠️ Come prepararsi",
        "guides": "📚 Dal corso e dalle guide ufficiali", "change": "← Modifica",
        "general_rule": "Regola generale", "depends": "Dipende dal contesto", "read_more": "Leggi di più",
        "finished": "Colloquio terminato", "question_of": "Domanda {asked} · al massimo {most}", "attempt": "tentativo {n}",
        "speaking": "🔊 sta parlando", "done": "✓ finito", "waiting": "⏸ aspetta la tua risposta",
        "your_turn": "Tocca a te: premi il microfono o scrivi sotto", "listening": "In ascolto", "you": "Tu",
        "mic_ready": "microfono pronto", "type_answers": "scrivi le risposte", "recording": "🔴 registrazione",
        "caption": "Sottotitoli dal vivo · {name}", "about_to_speak": "{name} sta per parlare...",
        "browser_voice": "🔊 {name} parla con la voce del tuo browser{why}.",
        "busy": " (la voce AI è occupata in questo momento)",
        "replay": "🔊 {name} sta parlando · premi play per riascoltare",
        "done_msg": "{name} ha terminato il colloquio. La tua valutazione è pronta.",
        "see_report": "Vedi la valutazione  →", "end_now": "Termina e vedi la valutazione",
        "scored_on": "Vieni valutato su", "transcript": "Trascrizione · prima i più recenti",
        "sending": "Invio...", "thinking": "{name} sta pensando...",
        "not_heard": "La registrazione non si sente. Registra di nuovo o scrivi la risposta.",
        "no_words": "Non si sentono parole. Registra di nuovo, un po' più vicino al microfono.",
        "not_sent": "La tua ultima risposta non è ancora stata inviata: “{answer}”", "send_again": "Invia di nuovo",
        "type_here": "...oppure scrivi la risposta",
        "report_sub": "Valutazione · tentativo {n}", "early_note": "Hai concluso il colloquio in anticipo, quindi questa valutazione si basa solo sulle tue risposte (numero di risposte: {n}). Va bene per esercitarsi; completa tutto il colloquio per un quadro più completo.", "same": "= uguale", "same_last": "= uguale all'ultima volta",
        "vs_last": "{d:.1f} rispetto all'ultima volta", "even": "Uguale in tutti i criteri: <b>{s}/5</b>.",
        "summary": "Punto più forte: <b>{best}</b> ({bs}/5). Da migliorare: <b>{worst}</b> ({ws}/5). Il consiglio è qui sotto.",
        "out_of_5": "su 5", "rubric_note": "Criteri fissi, da 1 a 5.", "grey": "In grigio il tentativo precedente.",
        "not_scored": "Grammatica, accento e scioltezza non vengono valutati.",
        "what_change": "Cosa cambiare, con le tue parole", "you_said": "Hai detto: “{q}”",
        "not_found": "(non trovato nelle tue risposte)", "based_on": "📚 Fonte: {src}",
        "phrases": "💬 Frasi da usare la prossima volta", "try_again": "Riprova e confronta",
        "back_prep": "Torna alla preparazione", "new_practice": "Nuovo esercizio",
        "progress": "I miei progressi",
        "rounds": "Esercizi: {n}, punteggio medio per esercizio (su 5)",
    },
}

# Names of the scoring criteria, by id.
CRITERIA = {
    "hr": {"answers_question": "Odgovara na pitanje", "structure": "Struktura (STAR)", "specific_details": "Konkretni detalji",
           "relevance": "Povezanost s oglasom za posao", "concise": "Sažeto i relevantno",
           "motivation": "Motivacija povezana s oglasom", "consistent_cv": "U skladu sa životopisom",
           "goal_of_question": "Odgovara na svrhu pitanja", "differentiation": "Pokazuje po čemu se razlikuješ",
           "honest_framing": "Iskreno i konstruktivno", "goal": "Vodi prema tvom cilju", "clear": "Jasno i strukturirano",
           "fits_person": "Prikladno osobi i situaciji", "specific": "Konkretno i precizno"},
    "it": {"answers_question": "Risponde alla domanda", "structure": "Struttura (STAR)", "specific_details": "Dettagli concreti",
           "relevance": "Pertinenza all'annuncio di lavoro", "concise": "Conciso e pertinente",
           "motivation": "Motivazione legata all'annuncio", "consistent_cv": "Coerente con il CV",
           "goal_of_question": "Coglie lo scopo della domanda", "differentiation": "Mostra cosa ti distingue",
           "honest_framing": "Onesto e costruttivo", "goal": "Va verso il tuo obiettivo", "clear": "Chiaro e strutturato",
           "fits_person": "Adatto alla persona e alla situazione", "specific": "Specifico e concreto"},
}

# Titles, partner names and roles of the four interviews (own scenarios are written in the chosen language).
INTERVIEWS = {
    "hr": {"one_way_ai": ("Jednosmjerni AI intervju", "Sustav za probir", "Automatizirani sustav za intervjue tvrtke koja zapošljava"),
           "behavioural": ("Bihevioralni intervju", None, "Voditeljica tima s kojom će novi zaposlenik raditi"),
           "hr_screening": ("Uvodni razgovor s HR-om", None, "Regruter u tvrtki koja zapošljava"),
           "classic_questions": ("Klasična pitanja (iz kolegija)", None, "HR menadžerica koja vodi drugi krug razgovora")},
    "it": {"one_way_ai": ("Colloquio AI unidirezionale", "Sistema di selezione", "Sistema automatico di colloqui dell'azienda che assume"),
           "behavioural": ("Colloquio comportamentale", None, "Team leader che lavorerà con il nuovo assunto"),
           "hr_screening": ("Colloquio conoscitivo con HR", None, "Recruiter dell'azienda che assume"),
           "classic_questions": ("Le domande classiche (dal corso)", None, "Responsabile HR che conduce il secondo colloquio")},
}


# Notes shown when something cannot be done right now (also used on the start pages).
for _lang, _texts in {
    "en": {"busy": "The AI is busy right now. Nothing you wrote is lost. Please try again in a moment.",
           "quota": "Tesfa has used up its free AI quota for now (too many requests). Nothing you wrote is lost. "
                    "Please wait a minute and try again. If it keeps happening, the daily quota is used up and it resets tomorrow.",
           "limit": "Tesfa has reached today's limit for the free online version. "
                    "Please come back tomorrow, or run it on your own computer with your own key.",
           "fb_fail": "The feedback could not be prepared right now. Your conversation is saved here. "
                      "Please press the feedback button again in a moment.",
           "no_voice_in": "Voice answers are not available right now. Type your answer below.",
           "nothing_yet": "My guide has nothing on that yet."},
    "hr": {"busy": "AI je trenutno zauzet. Ništa što si napisao nije izgubljeno. Pokušaj ponovno za trenutak.",
           "quota": "Tesfa je zasad potrošila besplatnu AI kvotu (previše zahtjeva). Ništa što si napisao nije izgubljeno. "
                    "Pričekaj minutu i pokušaj ponovno. Ako se to ponavlja, dnevna kvota je potrošena i obnavlja se sutra.",
           "limit": "Tesfa je dosegla današnje ograničenje besplatne online verzije. "
                    "Vrati se sutra ili je pokreni na svom računalu sa svojim ključem.",
           "fb_fail": "Povratna informacija trenutno se ne može pripremiti. Tvoj razgovor je spremljen ovdje. "
                      "Za trenutak ponovno pritisni gumb za povratnu informaciju.",
           "no_voice_in": "Glasovni odgovori trenutno nisu dostupni. Upiši odgovor ispod.",
           "nothing_yet": "Moj vodič zasad nema ništa o tome."},
    "it": {"busy": "L'AI è occupata in questo momento. Niente di quello che hai scritto è perso. Riprova tra un momento.",
           "quota": "Tesfa ha esaurito per ora la quota AI gratuita (troppe richieste). Niente di quello che hai scritto è perso. "
                    "Aspetta un minuto e riprova. Se succede ancora, la quota giornaliera è esaurita e si rinnova domani.",
           "limit": "Tesfa ha raggiunto il limite di oggi della versione online gratuita. "
                    "Torna domani, oppure avviala sul tuo computer con la tua chiave.",
           "fb_fail": "Il feedback non può essere preparato in questo momento. La tua conversazione è salvata qui. "
                      "Premi di nuovo il pulsante del feedback tra un momento.",
           "no_voice_in": "Le risposte vocali non sono disponibili in questo momento. Scrivi la risposta qui sotto.",
           "nothing_yet": "La mia guida per ora non ha niente su questo."},
}.items():
    TEXT[_lang].update(_texts)


def t(lang: str | None, key: str, **values) -> str:
    """A screen text in the conversation's language, with its {placeholders} filled in."""
    text = TEXT.get(lang or "en", {}).get(key) or TEXT["en"].get(key, "")
    try:
        return text.format(**values) if values else text
    except (KeyError, IndexError, ValueError):
        return text  # a label must never stop the page


def steps(lang: str | None) -> list[str]:
    return TEXT.get(lang or "en", TEXT["en"])["steps"]


def criterion(lang: str | None, cid: str, english: str) -> str:
    return CRITERIA.get(lang or "en", {}).get(cid, english)


def shown(scenario: dict) -> tuple[str, str, str]:
    """(title, partner name, partner role) as shown on the screen."""
    p = scenario["partner"]
    title, name, role = INTERVIEWS.get(scenario.get("language") or "en", {}).get(scenario.get("id", ""), (None, None, None))
    return title or scenario["title"], name or p["name"], role or p["role"]
