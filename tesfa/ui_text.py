"""The words on the screen during a conversation, in the language of the conversation.

The start pages stay in English, because that is where the language is chosen. From the
prep sheet to the report card, the labels follow the conversation, so a Croatian or Italian
practice is in one language from start to end. A missing text falls back to English.
"""

TEXT = {
    "en": {
        "tap_to_hear": "Tap to hear {name}",
        "press_to_answer": "Press to answer",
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
        "report_sub": "Report card · attempt {n}", "same": "= same", "same_last": "= same as last time",
        "vs_last": "{d:.1f} vs last time", "even": "Even across all criteria: <b>{s}/5</b> each.",
        "summary": "Strongest: <b>{best}</b> ({bs}/5). Work on next: <b>{worst}</b> ({ws}/5). The tip for it is below.",
        "out_of_5": "out of 5", "rubric_note": "Fixed rubric, 1 to 5.", "grey": "Grey shows your last attempt.",
        "not_scored": "Grammar, accent and fluency are not scored.",
        "what_change": "What to change, in your own words", "you_said": "You said: “{q}”",
        "not_found": "(not found in your answers)", "based_on": "📚 Based on: {src}",
        "phrases": "💬 Phrases you can use next time", "try_again": "Try again and compare",
        "back_prep": "Back to the prep sheet", "new_practice": "New practice",
        "progress": "My progress · this session",
        "rounds": "{n} practice round{s}, average score per round (out of 5)",
    },
    "hr": {
        "tap_to_hear": "Dodirni i poslušaj ({name})",
        "press_to_answer": "Pritisni za odgovor",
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
        "report_sub": "Izvještaj · pokušaj {n}", "same": "= isto", "same_last": "= isto kao prošli put",
        "vs_last": "{d:.1f} u odnosu na prošli put", "even": "Jednako u svim kriterijima: <b>{s}/5</b>.",
        "summary": "Najjače: <b>{best}</b> ({bs}/5). Sljedeće za poboljšati: <b>{worst}</b> ({ws}/5). Savjet je ispod.",
        "out_of_5": "od 5", "rubric_note": "Stalni kriteriji, od 1 do 5.", "grey": "Sivo je tvoj prošli pokušaj.",
        "not_scored": "Gramatika, naglasak i tečnost se ne ocjenjuju.",
        "what_change": "Što promijeniti, tvojim riječima", "you_said": "Tvoje riječi: “{q}”",
        "not_found": "(nije pronađeno u tvojim odgovorima)", "based_on": "📚 Izvor: {src}",
        "phrases": "💬 Rečenice za sljedeći put", "try_again": "Pokušaj ponovno i usporedi",
        "back_prep": "Natrag na pripremu", "new_practice": "Nova vježba",
        "progress": "Moj napredak · ova sesija",
        "rounds": "Broj vježbi: {n}, prosječna ocjena po vježbi (od 5)",
    },
    "it": {
        "tap_to_hear": "Tocca per ascoltare {name}",
        "press_to_answer": "Premi per rispondere",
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
        "report_sub": "Valutazione · tentativo {n}", "same": "= uguale", "same_last": "= uguale all'ultima volta",
        "vs_last": "{d:.1f} rispetto all'ultima volta", "even": "Uguale in tutti i criteri: <b>{s}/5</b>.",
        "summary": "Punto più forte: <b>{best}</b> ({bs}/5). Da migliorare: <b>{worst}</b> ({ws}/5). Il consiglio è qui sotto.",
        "out_of_5": "su 5", "rubric_note": "Criteri fissi, da 1 a 5.", "grey": "In grigio il tentativo precedente.",
        "not_scored": "Grammatica, accento e scioltezza non vengono valutati.",
        "what_change": "Cosa cambiare, con le tue parole", "you_said": "Hai detto: “{q}”",
        "not_found": "(non trovato nelle tue risposte)", "based_on": "📚 Fonte: {src}",
        "phrases": "💬 Frasi da usare la prossima volta", "try_again": "Riprova e confronta",
        "back_prep": "Torna alla preparazione", "new_practice": "Nuovo esercizio",
        "progress": "I miei progressi · questa sessione",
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
