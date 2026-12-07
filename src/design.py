"""AirSense visual system — quiet white pages, green ink, editorial type."""

SITE_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..700;1,9..144,300..700&family=Instrument+Sans:ital,wght@0,400..700;1,400..600&display=swap');

:root {
    --paper: #ffffff;
    --tint: #f6faf7;
    --tint-2: #eef6f1;
    --ink: #101f18;
    --ink-soft: #33473c;
    --muted: #64796c;
    --muted-2: #8b9c92;
    --green: #1f7a4f;
    --green-deep: #145737;
    --green-soft: rgba(31, 122, 79, .09);
    --line: #e2ede7;
    --line-soft: #edf4f0;
    --amber: #a87c25;
    --chart-line: #1f7a4f;
    --chart-rural: #b07a2a;
    --chart-grid: #e2ede7;
    --chart-text: #8b9c92;
    --chart-text-strong: #64796c;
    --chart-range: #9fc4b1;
    --chart-now: #33473c;
    --display: 'Fraunces', Georgia, 'Times New Roman', serif;
    --body: 'Instrument Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    --mono: ui-monospace, SFMono-Regular, Menlo, monospace;
    --radius: 22px;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: var(--paper) !important;
    color: var(--ink) !important;
    font-family: var(--body) !important;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(60% 40% at 80% -10%, rgba(31, 122, 79, .07), transparent 65%),
        radial-gradient(45% 35% at -5% 22%, rgba(31, 122, 79, .05), transparent 70%),
        #ffffff !important;
}

[data-testid="stHeader"] { background: transparent !important; backdrop-filter: none !important; pointer-events: none !important; }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"], [data-testid="stToolbar"] { display: none !important; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none !important; }

[data-testid="stMain"] { background: transparent !important; }
[data-testid="stMainBlockContainer"] {
    max-width: 1120px;
    padding: 1.6rem 2rem 4.5rem 2rem;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { line-height: 1.68; color: var(--ink-soft); }
[data-testid="stMarkdownContainer"] { font-family: var(--body); }
[data-testid="stMarkdownContainer"] p { font-size: .96rem; }
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 { font-family: var(--display); font-weight: 400; letter-spacing: -.02em; }

/* ------------------------------------------------------------------ shell */

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding-bottom: 1.1rem;
    padding-right: 3.4rem;
    border-bottom: 1px solid var(--line-soft);
}
.brand { display: flex; align-items: center; gap: .6rem; }
.brand svg { display: block; }
.brand-name {
    font-family: var(--display);
    font-size: 1.12rem;
    letter-spacing: -.02em;
    color: var(--ink);
}
.brand-name em { font-style: italic; color: var(--green); }
.topbar-meta { display: flex; align-items: center; gap: .9rem; }
.topbar-place { font-size: .82rem; color: var(--muted); }
.topbar-place b { color: var(--ink); font-weight: 500; }
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: .42rem;
    padding: .3rem .66rem;
    border-radius: 999px;
    border: 1px solid rgba(31, 122, 79, .22);
    background: var(--green-soft);
    color: var(--green-deep);
    font-size: .72rem;
    letter-spacing: .01em;
}
.status-pill::before {
    content: "";
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 0 3px rgba(31, 122, 79, .16);
}
.status-pill.demo { border-color: rgba(168, 124, 37, .28); background: rgba(168, 124, 37, .09); color: #7d5b14; }
.status-pill.demo::before { background: var(--amber); box-shadow: 0 0 0 3px rgba(168, 124, 37, .16); }

/* ------------------------------------------------------------- theme toggle */

.st-key-theme_toggle {
    position: fixed;
    top: 1.42rem;
    right: max(1.1rem, calc((100vw - 1120px) / 2 + 2rem));
    z-index: 1002;
    width: auto;
}
.st-key-theme_toggle button {
    width: 36px;
    height: 36px;
    min-height: 36px;
    padding: 0;
    border-radius: 50%;
    border: 1px solid var(--line);
    background: var(--paper);
    color: var(--green);
    font-size: 1rem;
    line-height: 1;
    box-shadow: 0 8px 22px rgba(16, 54, 36, .10);
    transition: transform .18s ease, border-color .18s ease, background .18s ease;
}
.st-key-theme_toggle button:hover {
    transform: translateY(-1px) rotate(-8deg);
    border-color: rgba(31, 122, 79, .4);
    background: var(--green-soft);
    color: var(--green-deep);
}

/* ------------------------------------------------------------------- hero */

.hero-copy { padding: 2.9rem 0 2.2rem 0; }
.eyebrow {
    display: inline-flex;
    align-items: center;
    gap: .55rem;
    font-size: .74rem;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: var(--green);
    font-weight: 500;
}
.eyebrow::before { content: ""; width: 26px; height: 1px; background: currentColor; opacity: .5; }
.hero-copy h1 {
    margin: .9rem 0 0 0;
    font-family: var(--display);
    font-weight: 350;
    font-size: clamp(2.7rem, 5.4vw, 4.35rem);
    line-height: 1.02;
    letter-spacing: -.035em;
    color: var(--ink);
}
.hero-copy h1 em { font-style: italic; color: var(--green); }
.hero-copy .hero-lede {
    margin: 1.1rem 0 0 0;
    max-width: 34rem;
    font-size: 1rem;
    line-height: 1.66;
    color: var(--muted);
}
.hero-lede b { color: var(--ink); font-weight: 500; }

.st-key-search_box {
    margin-top: 3.3rem;
    padding: 1.2rem 1.25rem 1.1rem 1.25rem;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: linear-gradient(160deg, #ffffff, var(--tint));
    box-shadow: 0 18px 50px rgba(16, 54, 36, .06);
}
.st-key-search_box .stTextInput { margin-top: .1rem; }
.st-key-search_box .stButton { margin-top: .45rem; }
.st-key-search_box [data-testid="stForm"] { border: 0 !important; padding: 0 !important; background: transparent !important; box-shadow: none !important; }
.st-key-search_box [data-testid="stFormSubmitButton"] { margin-top: .45rem; }
.search-label {
    font-family: var(--body);
    font-size: .7rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted-2);
    margin-bottom: .55rem;
}
.search-hint { font-size: .76rem; line-height: 1.6; color: var(--muted-2); margin-top: .6rem; }

/* ---------------------------------------------------------------- readout */

.now-wrap { padding-bottom: 1.4rem; }
.now-card {
    display: grid;
    grid-template-columns: minmax(190px, .62fr) minmax(0, 1.38fr);
    gap: 1.8rem;
    align-items: center;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: linear-gradient(150deg, #ffffff, var(--tint));
    padding: 1.5rem 1.7rem;
}
.now-aqi { display: flex; flex-direction: column; gap: .15rem; }
.now-kicker { font-size: .68rem; letter-spacing: .13em; text-transform: uppercase; color: var(--muted-2); }
.now-value {
    display: flex;
    align-items: baseline;
    gap: .5rem;
    font-family: var(--display);
    font-size: 3.4rem;
    line-height: 1;
    letter-spacing: -.04em;
    color: var(--ink);
}
.now-value small { font-family: var(--body); font-size: .72rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.now-band { font-size: .88rem; color: var(--ink-soft); }
.now-band b { color: var(--band, var(--green)); font-weight: 600; }
.now-source { font-size: .72rem; color: var(--muted-2); margin-top: .35rem; }
.pol-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .95rem 1.3rem; }
.pol { display: flex; flex-direction: column; gap: .32rem; }
.pol-top { display: flex; align-items: baseline; justify-content: space-between; gap: .4rem; }
.pol-name { font-size: .76rem; color: var(--muted); }
.pol-val { font-size: .92rem; font-weight: 600; color: var(--ink); font-variant-numeric: tabular-nums; }
.pol-val span { font-size: .66rem; font-weight: 400; color: var(--muted-2); margin-left: .15rem; }
.pol-track { height: 4px; border-radius: 999px; background: var(--line-soft); overflow: hidden; }
.pol-track i { display: block; height: 100%; border-radius: 999px; background: var(--bar, var(--green)); }

/* --------------------------------------------------------------- sections */

.section { padding-top: 2.6rem; }
.section-head { display: flex; align-items: flex-end; justify-content: space-between; gap: .8rem 2rem; flex-wrap: wrap; }
.section-kicker { font-size: .72rem; letter-spacing: .13em; text-transform: uppercase; color: var(--green); }
.section-title {
    margin: .45rem 0 0 0;
    font-family: var(--display);
    font-weight: 350;
    font-size: clamp(1.65rem, 3vw, 2.2rem);
    letter-spacing: -.03em;
    color: var(--ink);
}
.section-note { max-width: 27rem; font-size: .88rem; line-height: 1.6; color: var(--muted); }
.section-body { margin-top: 1.35rem; }

/* -------------------------------------------------------------- controls */

.stButton > button, .stFormSubmitButton > button {
    border-radius: 999px;
    border: 1px solid var(--line);
    background: #ffffff;
    color: var(--ink);
    font-family: var(--body);
    font-size: .86rem;
    font-weight: 500;
    padding: .5rem 1rem;
    box-shadow: none;
    transition: background .16s ease, border-color .16s ease, color .16s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    border-color: rgba(31, 122, 79, .35);
    color: var(--green-deep);
    background: var(--green-soft);
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"],
.stFormSubmitButton > button[kind="primaryFormSubmit"] {
    background: var(--green) !important;
    border-color: var(--green) !important;
    color: #ffffff !important;
}
.stButton > button[kind="primary"] p, .stFormSubmitButton > button[kind="primary"] p,
[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] div,
[data-testid="stBaseButton-primary"] span,
[data-testid="stBaseButton-primaryFormSubmit"] p,
[data-testid="stBaseButton-primaryFormSubmit"] div,
[data-testid="stBaseButton-primaryFormSubmit"] span,
.stFormSubmitButton > button[kind="primaryFormSubmit"] p {
    color: #ffffff !important;
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: var(--green-deep) !important;
    border-color: var(--green-deep) !important;
    color: #ffffff !important;
}
.stTextInput input {
    border-radius: 12px !important;
    border: 1px solid var(--line) !important;
    background: #ffffff !important;
    color: var(--ink) !important;
    font-family: var(--body) !important;
    font-size: .9rem !important;
    padding: .55rem .8rem !important;
}
.stTextInput input::placeholder { color: var(--muted-2) !important; }
.stTextInput input:focus { border-color: rgba(31, 122, 79, .45) !important; box-shadow: 0 0 0 3px rgba(31, 122, 79, .1) !important; }
.stTextInput label, .stSelectbox label { font-family: var(--body) !important; font-size: .72rem !important; color: var(--muted) !important; }
.stSelectbox [data-baseweb="select"] > div {
    border-radius: 12px !important;
    border-color: var(--line) !important;
    background: #ffffff !important;
    font-size: .84rem;
}

[data-testid="stPills"] button, [data-testid="stButtonGroup"] button {
    border-radius: 999px !important;
    border: 1px solid var(--line) !important;
    background: #ffffff !important;
    color: var(--muted) !important;
    font-family: var(--body) !important;
    font-size: .78rem !important;
    padding: .28rem .7rem !important;
    min-height: 0 !important;
}
[data-testid="stPills"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[kind="pillsActive"],
[data-testid="stPills"] button[kind="pillsActive"],
[data-testid="stBaseButton-pillsActive"] {
    background: var(--green-soft) !important;
    border-color: var(--green) !important;
    color: var(--green-deep) !important;
    box-shadow: inset 0 0 0 1px var(--green);
}

/* -------------------------------------------------------------- chat fab */

.st-key-chat_fab {
    position: fixed;
    right: 24px;
    bottom: 24px;
    z-index: 1000;
    width: auto;
}
.st-key-chat_fab button {
    width: 58px;
    height: 58px;
    padding: 0;
    border-radius: 50%;
    border: 0;
    font-size: 1.35rem;
    line-height: 1;
    color: #ffffff;
    background: linear-gradient(150deg, #2b9263, var(--green-deep));
    box-shadow: 0 14px 34px rgba(20, 87, 55, .32);
}
.st-key-chat_fab button:hover {
    background: linear-gradient(150deg, #34a773, var(--green));
    color: #ffffff;
    transform: translateY(-2px);
}

/* ------------------------------------------------------- assistant dashboard */

html.airsense-chat-open body { overflow: hidden !important; }
html.airsense-chat-open [data-testid="stHeader"] { display: none !important; }
html.airsense-chat-open .stApp { overflow: hidden !important; }
html.airsense-chat-open .st-key-chat_fab { display: none !important; }
html.airsense-chat-open [data-baseweb="popover"] { z-index: 2147483646 !important; }
html.airsense-chat-open [data-baseweb="popover"] [role="listbox"] { position: relative; z-index: 2147483646 !important; }

.st-key-chat_dash {
    position: fixed;
    inset: 0;
    z-index: 900000;
    width: auto;
    height: 100dvh;
    max-height: none;
    padding: clamp(10px, 2.2vw, 30px);
    overflow-y: auto;
    overflow-x: hidden;
    background:
        radial-gradient(760px circle at var(--glow-x, 50vw) var(--glow-y, 34vh),
            rgba(52, 167, 115, .30), transparent 62%),
        radial-gradient(980px circle at calc(100% - var(--glow-x, 50vw)) calc(100% - var(--glow-y, 34vh)),
            rgba(31, 122, 79, .14), transparent 66%),
        linear-gradient(155deg, #f7fdf9 0%, #e8f7ef 48%, #fbfefc 100%);
    animation: chat-dash-in .24s ease-out both;
}
@keyframes chat-dash-in {
    from { opacity: 0; }
    to { opacity: 1; }
}
.st-key-chat_dash::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image: radial-gradient(rgba(31, 122, 79, .13) 1px, transparent 1px);
    background-size: 22px 22px;
    mask-image: radial-gradient(78% 70% at 50% 42%, #000 0%, transparent 80%);
    -webkit-mask-image: radial-gradient(78% 70% at 50% 42%, #000 0%, transparent 80%);
    opacity: .55;
}

.st-key-chat_shell {
    position: relative;
    width: min(1000px, 100%);
    margin: 0 auto;
    padding: clamp(15px, 2.1vw, 28px);
    gap: .62rem !important;
    border: 1px solid rgba(255, 255, 255, .82);
    border-radius: 28px;
    background: rgba(255, 255, 255, .74);
    box-shadow: 0 32px 90px rgba(12, 44, 29, .16), inset 0 1px 0 rgba(255, 255, 255, .9);
    backdrop-filter: blur(22px) saturate(1.12);
    -webkit-backdrop-filter: blur(22px) saturate(1.12);
}

.st-key-chat_close {
    position: absolute !important;
    top: 14px;
    right: 14px;
    width: 34px;
    z-index: 6;
}
.st-key-chat_close button {
    width: 34px !important;
    height: 34px !important;
    min-height: 34px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    font-size: .84rem !important;
    color: var(--muted) !important;
    background: rgba(255, 255, 255, .72) !important;
    border: 1px solid var(--line) !important;
    box-shadow: 0 8px 20px rgba(12, 44, 29, .08);
}
.st-key-chat_close button:hover { color: var(--green-deep) !important; border-color: rgba(31, 122, 79, .32) !important; }

.chat-dash-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: .1rem 2.9rem .35rem .1rem;
}
.chat-dash-brand { display: flex; align-items: center; gap: .7rem; min-width: 0; }
.chat-dash-mark {
    width: 42px;
    height: 42px;
    flex: 0 0 42px;
    display: grid;
    place-items: center;
    border-radius: 14px;
    font-size: 1.12rem;
    color: #ffffff;
    background: linear-gradient(145deg, #34a773, #145537);
    box-shadow: 0 10px 24px rgba(20, 87, 55, .28);
}
.chat-dash-title {
    font-family: var(--display);
    font-size: clamp(1.35rem, 2.3vw, 1.78rem);
    font-weight: 400;
    letter-spacing: -.03em;
    line-height: 1.04;
    color: var(--ink);
}
.chat-dash-title span { color: var(--green); font-style: italic; }
.chat-dash-sub { margin-top: .22rem; font-size: .72rem; color: var(--muted-2); }
.chat-dash-live {
    display: inline-flex;
    align-items: center;
    gap: .42rem;
    padding: .34rem .72rem;
    border-radius: 999px;
    border: 1px solid rgba(31, 122, 79, .16);
    background: rgba(255, 255, 255, .72);
    color: var(--green-deep);
    font-size: .68rem;
    white-space: nowrap;
}
.chat-dash-live i {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 0 3px rgba(31, 122, 79, .12);
}

.st-key-chat_controls {
    position: relative;
    z-index: 20;
}
.st-key-chat_controls [data-testid="stHorizontalBlock"] { gap: .5rem !important; align-items: flex-end; }
.st-key-chat_dash [data-testid="stSelectbox"] { margin-bottom: 0; }
.st-key-chat_dash [data-testid="stSelectbox"] label p {
    font-size: .61rem;
    letter-spacing: .11em;
    text-transform: uppercase;
    color: var(--muted-2);
}
.st-key-chat_dash [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 42px;
    border-radius: 13px;
    border-color: var(--line);
    background: rgba(255, 255, 255, .75);
    font-size: .8rem;
    color: var(--ink-soft);
}
.st-key-chat_controls .stButton button {
    min-height: 42px;
    padding: .4rem .8rem;
    border-radius: 999px;
    font-size: .74rem;
    color: var(--muted);
    background: rgba(255, 255, 255, .7);
    border: 1px solid var(--line);
    white-space: nowrap;
}
.st-key-chat_controls .stButton button:hover {
    color: var(--green-deep);
    border-color: rgba(31, 122, 79, .34);
    background: #ffffff;
}

.st-key-chat_thread {
    height: clamp(300px, 52vh, 560px) !important;
    flex: 0 0 auto !important;
    min-height: 250px;
    max-height: none !important;
    padding: .8rem .9rem !important;
    overflow-y: auto !important;
    border: 1px solid var(--line-soft) !important;
    border-radius: 20px;
    background: rgba(255, 255, 255, .52);
    scroll-behavior: smooth;
}
.st-key-chat_thread > div { height: auto !important; }
.st-key-chat_thread [data-testid="stVerticalBlock"] { gap: .62rem; }

.chat-empty {
    padding: clamp(1.4rem, 4.2vh, 2.7rem) .5rem 1.1rem;
    text-align: center;
}
.chat-empty-kicker {
    font-size: .62rem;
    letter-spacing: .16em;
    text-transform: uppercase;
    color: var(--green);
}
.chat-empty h2 {
    margin: .34rem 0 .5rem;
    font-family: var(--display);
    font-size: clamp(2.3rem, 5vw, 3.5rem);
    font-weight: 400;
    letter-spacing: -.045em;
    line-height: 1;
    color: var(--ink);
}
.chat-empty p {
    max-width: 35rem;
    margin: 0 auto;
    font-size: .92rem;
    line-height: 1.65;
    color: var(--muted);
}
.chat-empty-sig {
    margin-top: .85rem;
    font-size: .65rem;
    letter-spacing: .09em;
    text-transform: uppercase;
    color: var(--muted-2);
}

.st-key-chat_thread .stButton button {
    width: 100%;
    min-height: 56px;
    padding: .6rem .78rem;
    justify-content: flex-start;
    text-align: left;
    white-space: normal;
    line-height: 1.4;
    border-radius: 15px;
    border: 1px solid var(--line);
    background: rgba(255, 255, 255, .64);
    color: var(--muted);
    font-size: .78rem;
    transition: transform .16s ease, border-color .16s ease, background .16s ease;
}
.st-key-chat_thread .stButton button:hover {
    transform: translateY(-1px);
    border-color: rgba(31, 122, 79, .34);
    background: #ffffff;
    color: var(--green-deep);
}

.st-key-chat_dash [data-testid="stChatMessage"] {
    background: transparent !important;
    padding: .1rem 0 !important;
}
.st-key-chat_dash [data-testid="stChatMessageAvatarUser"],
.st-key-chat_dash [data-testid="stChatMessageAvatarAssistant"],
.st-key-chat_dash [data-testid="stChatMessageAvatar"] { display: flex !important; }
.st-key-chat_dash [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
    padding: .78rem .92rem;
    border: 1px solid rgba(31, 122, 79, .10);
    border-radius: 17px 17px 17px 6px;
    background: rgba(255, 255, 255, .84);
    color: var(--ink-soft);
    font-size: .89rem;
    line-height: 1.68;
    box-shadow: 0 8px 26px rgba(12, 44, 29, .05);
}
.st-key-chat_dash [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] p {
    font-size: .89rem !important;
    line-height: 1.68;
    margin: 0 0 .45rem 0;
}
.st-key-chat_dash [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] p:last-child { margin-bottom: 0; }
.st-key-chat_dash [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"],
.st-key-chat_dash [data-testid="stChatMessage"][data-testid*="user"] [data-testid="stChatMessageContent"] {
    border-radius: 17px 17px 6px 17px;
    border-color: rgba(31, 122, 79, .18);
    background: linear-gradient(150deg, rgba(31, 122, 79, .13), rgba(31, 122, 79, .06));
    color: var(--green-deep);
}

.st-key-chat_composer [data-testid="stForm"] {
    margin: 0 !important;
    padding: .42rem .45rem !important;
    border: 1px solid rgba(31, 122, 79, .17) !important;
    border-radius: 18px !important;
    background: rgba(255, 255, 255, .87) !important;
    box-shadow: 0 14px 34px rgba(12, 44, 29, .08) !important;
}
.st-key-chat_composer [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: .4rem !important;
    align-items: center;
}
.st-key-chat_composer [data-testid="stForm"] [data-testid="stColumn"] { min-width: 0; }
.st-key-chat_composer [data-testid="stForm"] [data-testid="stColumn"]:last-child { flex: 0 0 46px; }
.st-key-chat_composer .stTextInput { margin-bottom: 0; }
.st-key-chat_composer .stTextInput input {
    height: 46px !important;
    padding: 0 .5rem !important;
    border: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    color: var(--ink) !important;
    font-size: .92rem !important;
}
.st-key-chat_composer .stTextInput input:focus { box-shadow: none !important; border: 0 !important; }
.st-key-chat_composer [data-testid="InputInstructions"] { display: none !important; }
.st-key-chat_composer .stFormSubmitButton button {
    width: 44px !important;
    height: 44px !important;
    min-height: 44px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    font-size: 1.05rem !important;
}

.st-key-chat_dash [data-testid="stExpander"] {
    border: 1px solid var(--line-soft) !important;
    border-radius: 14px !important;
    background: rgba(255, 255, 255, .48) !important;
}
.st-key-chat_dash [data-testid="stExpander"] summary { font-size: .74rem; color: var(--muted); }
.st-key-chat_dash [data-testid="stExpander"] p { font-size: .74rem; color: var(--muted-2); line-height: 1.55; }

.chat-dash-foot {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: .05rem .25rem 0;
    font-size: .63rem;
    color: var(--muted-2);
}
.chat-dash-foot b { color: var(--muted); font-weight: 500; }

.st-key-glow_bridge {
    position: fixed !important;
    left: 0;
    bottom: 0;
    width: 1px !important;
    height: 1px !important;
    min-height: 0 !important;
    overflow: hidden !important;
    opacity: 0;
    pointer-events: none;
}

@media (max-width: 720px) {
    .st-key-chat_dash { padding: 8px; }
    .st-key-chat_shell { padding: 14px 12px 12px; border-radius: 21px; }
    .chat-dash-head { padding-right: 2.4rem; flex-wrap: wrap; gap: .5rem; }
    .chat-dash-live { display: none; }
    .chat-dash-sub { font-size: .66rem; }
    .st-key-chat_thread { height: calc(100dvh - 380px) !important; min-height: 210px; }
    .chat-empty { padding-top: 1.1rem; }
    .chat-empty h2 { font-size: 2.15rem; }
    .chat-empty p { font-size: .84rem; }
    .st-key-chat_thread .stButton button { min-height: 48px; font-size: .72rem; }
    .st-key-chat_thread [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: .35rem !important; }
    .st-key-chat_thread [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 100% !important;
    }
    .chat-dash-foot { display: none; }
}
@media (max-height: 700px) and (min-width: 721px) {
    .st-key-chat_thread { height: 46vh !important; min-height: 220px; }
    .chat-empty { padding-top: .9rem; }
    .chat-dash-foot { display: none; }
}

/* ------------------------------------------------------- panels & charts */

.panel {
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: linear-gradient(160deg, #ffffff, var(--tint));
    padding: 1.05rem 1.2rem .9rem 1.2rem;
}
.panel-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: .35rem;
}
.panel-label {
    font-size: .67rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted-2);
}
.panel-badge {
    font-size: .68rem;
    color: var(--green-deep);
    background: var(--green-soft);
    border: 1px solid rgba(31, 122, 79, .16);
    border-radius: 999px;
    padding: .18rem .55rem;
    white-space: nowrap;
}
.panel-foot {
    border-top: 1px solid var(--line-soft);
    margin-top: .8rem;
    padding-top: .55rem;
    font-size: .67rem;
    color: var(--muted-2);
}
.panel svg { width: 100%; height: auto; display: block; margin-top: .3rem; }

.chart-legend {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: .5rem 1rem;
    margin-top: .15rem;
    font-size: .62rem;
    color: var(--muted-2);
}
.chart-legend span { display: inline-flex; align-items: center; gap: .28rem; }
.chart-legend i { width: 7px; height: 7px; border-radius: 2px; display: inline-block; }
.chart-unit { margin-left: auto; letter-spacing: .1em; text-transform: uppercase; font-size: .6rem; }
.chart-empty { padding: 2rem; text-align: center; color: var(--muted-2); font-size: .8rem; }

.stat-row {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: .9rem;
    margin-top: .9rem;
    padding-top: .9rem;
    border-top: 1px solid var(--line-soft);
}
.stat-row div { display: flex; flex-direction: column; gap: .14rem; }
.stat-row span { font-size: .61rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.stat-row b { font-family: var(--display); font-weight: 400; font-size: 1.02rem; color: var(--ink); letter-spacing: -.01em; line-height: 1.2; }
.stat-row small { font-size: .66rem; color: var(--muted-2); }

.subhead {
    margin: 1.25rem 0 .65rem 0;
    font-size: .67rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted-2);
}
.day-strip { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .55rem; }
.day-chip {
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    gap: .16rem;
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: .65rem .7rem .55rem .8rem;
    background: #ffffff;
}
.day-chip::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--band);
    opacity: .85;
}
.day-name { font-size: .63rem; letter-spacing: .08em; text-transform: uppercase; color: var(--muted-2); }
.day-aqi { font-family: var(--display); font-size: 1.45rem; line-height: 1; color: var(--ink); }
.day-range { font-size: .65rem; color: var(--muted-2); }
.day-bar { height: 4px; border-radius: 999px; background: var(--line-soft); overflow: hidden; margin-top: .2rem; }
.day-bar i { display: block; width: 100%; background: var(--band); opacity: .75; }
.day-band { font-size: .59rem; color: var(--band); font-weight: 500; }

/* ------------------------------------------------------------- history */

.st-key-history_range, .st-key-rank_scope { margin: .35rem 0 .9rem 0; }
.history-body { margin-top: 0; }

.heat {
    margin-top: .75rem;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: #ffffff;
    padding: .9rem 1.05rem 1rem 1.05rem;
    overflow-x: auto;
}
.heat-head {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: .55rem;
    font-size: .64rem;
    letter-spacing: .09em;
    text-transform: uppercase;
    color: var(--muted-2);
}
.heat-grid {
    display: grid;
    grid-template-columns: 46px repeat(24, minmax(0, 1fr));
    gap: 3px;
    align-items: center;
    min-width: 470px;
}
.heat-date { font-size: .6rem; color: var(--muted-2); white-space: nowrap; }
.heat-cell { height: 13px; border-radius: 3px; display: block; opacity: .88; }
.heat-cell.empty { background: #f3f7f5; }

/* ------------------------------------------------------------ advisory */

.health-body { margin-top: 0; }
.advisory {
    position: relative;
    overflow: hidden;
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: linear-gradient(150deg, #ffffff, var(--tint));
    padding: 1.3rem 1.45rem 1.1rem 1.55rem;
}
.advisory::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 4px;
    background: var(--band);
}
.advisory-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; }
.advisory-kicker { font-size: .67rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted-2); }
.advisory-verdict {
    margin-top: .18rem;
    font-family: var(--display);
    font-weight: 400;
    font-size: 2rem;
    line-height: 1.1;
    letter-spacing: -.03em;
    color: var(--ink);
}
.advisory-aqi { text-align: right; flex: 0 0 auto; }
.advisory-aqi b {
    display: block;
    font-family: var(--display);
    font-weight: 400;
    font-size: 1.85rem;
    line-height: 1;
    color: var(--band);
}
.advisory-aqi span { font-size: .6rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.advisory-body { max-width: 52rem; margin: .75rem 0 0 0; font-size: .9rem; line-height: 1.66; color: var(--ink-soft); }
.advisory-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .9rem; margin-top: 1rem; }
.advisory-grid div { display: flex; flex-direction: column; gap: .12rem; border-top: 1px solid var(--line-soft); padding-top: .6rem; }
.advisory-grid span { font-size: .61rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.advisory-grid b { font-size: .92rem; font-weight: 600; color: var(--ink); }
.advisory-grid small { font-size: .67rem; color: var(--muted-2); }
.advisory-foot { margin-top: .9rem; font-size: .64rem; color: var(--muted-2); }

/* ------------------------------------------------------- city vs rural */

.compare-body { display: flex; flex-direction: column; gap: 1rem; }
.compare-top {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
    align-items: stretch;
    gap: .9rem;
}
.compare-card {
    border: 1px solid var(--line);
    border-radius: var(--radius);
    background: linear-gradient(160deg, #ffffff, var(--tint));
    padding: 1.05rem 1.2rem 1rem 1.2rem;
    display: flex;
    flex-direction: column;
    gap: .12rem;
}
.compare-tag { font-size: .64rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.compare-card b { font-family: var(--display); font-weight: 400; font-size: 2.6rem; line-height: 1; letter-spacing: -.02em; }
.compare-card small { font-size: .76rem; color: var(--ink-soft); }
.compare-where { margin-top: .3rem; font-size: .62rem; color: var(--muted-2); font-variant-numeric: tabular-nums; }
.compare-delta {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: .1rem;
    min-width: 10.5rem;
    padding: .9rem 1rem;
    border-radius: var(--radius);
    border: 1px dashed var(--line);
    background: var(--tint);
    text-align: center;
}
.compare-delta span { font-size: .61rem; letter-spacing: .1em; text-transform: uppercase; color: var(--muted-2); }
.compare-delta b { font-family: var(--display); font-weight: 400; font-size: 2rem; line-height: 1; color: var(--ink); font-variant-numeric: tabular-nums; }
.compare-delta small { font-size: .64rem; color: var(--muted); }
.compare-delta.up b { color: var(--chart-line); }
.compare-delta.down b { color: var(--chart-rural); }
.compare-chart { margin-top: 0; }
.compare-legend { display: flex; gap: 1rem; flex-wrap: wrap; margin: .5rem 0 .1rem 0; font-size: .67rem; color: var(--muted); }
.compare-legend span { display: inline-flex; align-items: center; gap: .32rem; }
.compare-legend i { width: 16px; height: 3px; border-radius: 999px; display: inline-block; }
.compare-bottom { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 1rem; }
.gap-list { display: flex; flex-direction: column; gap: .45rem; margin-top: .55rem; }
.gap-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 76px 108px 42px;
    align-items: center;
    gap: .55rem;
    font-size: .74rem;
}
.gap-label { display: flex; flex-direction: column; gap: .02rem; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.gap-label small { font-size: .58rem; color: var(--muted-2); }
.gap-values { text-align: right; font-variant-numeric: tabular-nums; color: var(--ink); font-weight: 600; }
.gap-values i { font-style: normal; color: var(--muted-2); font-weight: 400; }
.gap-track { display: block; height: 6px; border-radius: 999px; background: var(--line-soft); overflow: hidden; }
.gap-track i { display: block; height: 100%; border-radius: 999px; opacity: .85; }
.gap-ratio { text-align: right; font-size: .68rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.gap-empty { font-size: .78rem; color: var(--muted-2); padding: .4rem 0; }
.compare-insights { margin: .6rem 0 0 0; padding-left: 1.05rem; display: flex; flex-direction: column; gap: .55rem; }
.compare-insights li { font-size: .78rem; line-height: 1.55; color: var(--ink-soft); }
.compare-insights li::marker { color: var(--green); }

/* pollutant sub-index chips */
.pol-sub { display: flex; align-items: center; justify-content: space-between; gap: .35rem; font-size: .6rem; color: var(--muted-2); }
.pol-note { grid-column: 1 / -1; border-top: 1px solid var(--line-soft); padding-top: .5rem; font-size: .6rem; line-height: 1.4; color: var(--muted-2); }
.pol-lead { margin-left: .32rem; font-style: normal; font-size: .55rem; letter-spacing: .07em; text-transform: uppercase; color: var(--green); }

/* ---------------------------------------------------------------- footer */

.site-footer {
    margin-top: 3.6rem;
    padding-top: 1.4rem;
    border-top: 1px solid var(--line-soft);
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.5rem;
    flex-wrap: wrap;
    font-size: .74rem;
    line-height: 1.65;
    color: var(--muted-2);
}
.site-footer b { color: var(--muted); font-weight: 500; }

/* ---------------------------------------------------------------- mobile */

@media (max-width: 900px) {
    .hero-copy { padding: 1.9rem 0 .4rem 0; }
    .st-key-search_box { margin-top: .6rem; max-width: 480px; }
    .now-card { grid-template-columns: 1fr; gap: 1.2rem; padding: 1.3rem 1.25rem; }
    .pol-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .9rem 1.2rem; }
    .topbar-place { display: none; }
    .stat-row { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .8rem; }
    .day-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .advisory-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .compare-top { grid-template-columns: 1fr; }
    .compare-delta { min-width: 0; flex-direction: row; gap: .7rem; align-items: baseline; }
    .compare-bottom { grid-template-columns: 1fr; }
}

@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] { padding: 1rem .9rem 5.5rem .9rem; }
    .hero-copy h1 { font-size: clamp(2.4rem, 11vw, 3.1rem); }
    .hero-copy .hero-lede { font-size: .93rem; }
    .topbar { padding-bottom: .85rem; }
    .status-pill { font-size: .66rem; padding: .26rem .55rem; }
    .now-value { font-size: 2.9rem; }
    .section { padding-top: 2rem; }
    .section-head { gap: .6rem; }
    .section-note { font-size: .84rem; }
    .st-key-chat_fab { right: 16px; bottom: 16px; }
    .st-key-chat_fab button { width: 54px; height: 54px; font-size: 1.25rem; }
    .site-footer { margin-top: 2.4rem; gap: .6rem; }
    .panel { padding: .9rem .85rem .8rem .9rem; border-radius: 18px; }
    .panel-head { align-items: flex-start; gap: .5rem; }
    .panel-badge { font-size: .6rem; }
    .day-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .advisory { padding: 1.05rem 1rem .95rem 1.15rem; border-radius: 18px; }
    .advisory-verdict { font-size: 1.6rem; }
    .advisory-grid { grid-template-columns: 1fr; gap: .55rem; }
    .compare-card { padding: .9rem 1rem .85rem 1rem; border-radius: 18px; }
    .compare-card b { font-size: 2.2rem; }
    .compare-delta { padding: .75rem .9rem; border-radius: 18px; flex-wrap: wrap; }
    .gap-row { grid-template-columns: minmax(0, 1fr) 92px 44px 34px; gap: .35rem; }
    .gap-values { font-size: .72rem; white-space: nowrap; }
    .gap-label small { display: none; }
    .heat { padding: .8rem .85rem .85rem .85rem; border-radius: 18px; overflow-x: hidden; }
    .heat-grid { grid-template-columns: 32px repeat(24, minmax(0, 1fr)); gap: 2px; min-width: 0; }
    .heat-cell { height: 10px; border-radius: 2px; }
    .heat-date { font-size: .55rem; }
    .panel svg { height: 132px; }
    .panel svg text { display: none; }
    .pol-lead { display: block; margin-left: 0; margin-top: .1rem; }
}

@media (hover: none) {
    .stButton > button:hover, .st-key-chat_fab button:hover { transform: none; }
}

/* ------------------------------------------------------------- dark theme */

html:has(.airsense-dark) {
    color-scheme: dark;
    --paper: #050b0a;
    --tint: #0a1412;
    --tint-2: #0e1b17;
    --ink: #e9f5ee;
    --ink-soft: #b9ccc1;
    --muted: #8ba598;
    --muted-2: #6d8478;
    --green: #4bd99b;
    --green-deep: #8af0c0;
    --green-soft: rgba(75, 217, 155, .12);
    --line: rgba(122, 200, 164, .18);
    --line-soft: rgba(122, 200, 164, .10);
    --amber: #e2b45f;
    --chart-line: #5fe3ac;
    --chart-rural: #e6b866;
    --chart-grid: rgba(122, 200, 164, .17);
    --chart-text: #7e998b;
    --chart-text-strong: #9db6a9;
    --chart-range: #3f7f63;
    --chart-now: #c9e7d9;
}

html:has(.airsense-dark) [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(58% 42% at 82% -8%, rgba(63, 191, 138, .16), transparent 62%),
        radial-gradient(50% 40% at -8% 16%, rgba(92, 122, 220, .13), transparent 70%),
        radial-gradient(52% 44% at 50% 112%, rgba(126, 76, 196, .12), transparent 72%),
        #050b0a !important;
}
html:has(.airsense-dark) [data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: -10%;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(1.1px 1.1px at 18% 24%, rgba(255, 255, 255, .85), transparent 62%),
        radial-gradient(1px 1px at 72% 12%, rgba(214, 245, 230, .7), transparent 62%),
        radial-gradient(1.4px 1.4px at 44% 68%, rgba(255, 246, 220, .72), transparent 62%),
        radial-gradient(.9px .9px at 86% 54%, rgba(190, 220, 255, .62), transparent 62%),
        radial-gradient(1px 1px at 8% 82%, rgba(255, 255, 255, .55), transparent 62%),
        radial-gradient(1.6px 1.6px at 62% 88%, rgba(180, 255, 220, .5), transparent 62%);
    background-size: 340px 340px, 460px 460px, 560px 560px, 620px 620px, 720px 720px, 840px 840px;
    background-position: 0 0, 90px 140px, 210px 40px, 30px 260px, 140px 80px, 300px 200px;
    opacity: .7;
    animation: airsense-star-drift 220s linear infinite;
}
html:has(.airsense-dark) [data-testid="stMain"] {
    position: relative;
    z-index: 1;
}
@keyframes airsense-star-drift {
    from { transform: translate3d(0, 0, 0); }
    to { transform: translate3d(-140px, 70px, 0); }
}
html:has(.airsense-dark) [data-testid="stHeader"] { background: transparent !important; }

html:has(.airsense-dark) .topbar { border-bottom-color: var(--line-soft); }
html:has(.airsense-dark) .brand svg path[stroke] { stroke: var(--green); }
html:has(.airsense-dark) .brand svg path[fill] { fill: var(--green); }
html:has(.airsense-dark) .status-pill { border-color: rgba(75, 217, 155, .28); color: var(--green-deep); }
html:has(.airsense-dark) .status-pill.demo { border-color: rgba(226, 180, 95, .3); background: rgba(226, 180, 95, .1); color: var(--amber); }

html:has(.airsense-dark) .st-key-search_box,
html:has(.airsense-dark) .now-card,
html:has(.airsense-dark) .panel,
html:has(.airsense-dark) .advisory {
    background: linear-gradient(155deg, #0c1714 0%, var(--tint) 100%);
    box-shadow: 0 22px 60px rgba(0, 0, 0, .35);
}
html:has(.airsense-dark) .st-key-search_box { border-color: var(--line); }
html:has(.airsense-dark) .day-chip,
html:has(.airsense-dark) .heat {
    background: #08110f;
    border-color: var(--line);
}
html:has(.airsense-dark) .heat-cell.empty { background: #101d18; }
html:has(.airsense-dark) .compare-card,
html:has(.airsense-dark) .compare-delta {
    background: linear-gradient(155deg, #0c1714 0%, var(--tint) 100%);
    border-color: var(--line);
}

html:has(.airsense-dark) .stButton > button,
html:has(.airsense-dark) .stFormSubmitButton > button {
    background: #0b1613;
    border-color: var(--line);
    color: var(--ink);
}
html:has(.airsense-dark) .stButton > button:hover,
html:has(.airsense-dark) .stFormSubmitButton > button:hover {
    border-color: rgba(75, 217, 155, .4);
    color: var(--green-deep);
    background: var(--green-soft);
}
html:has(.airsense-dark) .stButton > button[kind="primary"],
html:has(.airsense-dark) .stFormSubmitButton > button[kind="primary"],
html:has(.airsense-dark) [data-testid="stBaseButton-primary"],
html:has(.airsense-dark) [data-testid="stBaseButton-primaryFormSubmit"],
html:has(.airsense-dark) .stFormSubmitButton > button[kind="primaryFormSubmit"] {
    background: linear-gradient(150deg, #52e0a4, #2fae77) !important;
    border-color: transparent !important;
    color: #04120c !important;
}
html:has(.airsense-dark) .stButton > button[kind="primary"] p,
html:has(.airsense-dark) .stFormSubmitButton > button[kind="primary"] p,
html:has(.airsense-dark) [data-testid="stBaseButton-primary"] p,
html:has(.airsense-dark) [data-testid="stBaseButton-primary"] div,
html:has(.airsense-dark) [data-testid="stBaseButton-primary"] span,
html:has(.airsense-dark) [data-testid="stBaseButton-primaryFormSubmit"] p,
html:has(.airsense-dark) .stFormSubmitButton > button[kind="primaryFormSubmit"] p {
    color: #04120c !important;
}
html:has(.airsense-dark) .stButton > button[kind="primary"]:hover,
html:has(.airsense-dark) .stFormSubmitButton > button[kind="primary"]:hover,
html:has(.airsense-dark) [data-testid="stBaseButton-primary"]:hover,
html:has(.airsense-dark) [data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: linear-gradient(150deg, #6bf0b8, #3fc98e) !important;
    border-color: transparent !important;
    color: #04120c !important;
}

html:has(.airsense-dark) .stTextInput input {
    background: #08110f !important;
    border-color: var(--line) !important;
    color: var(--ink) !important;
}
html:has(.airsense-dark) .stTextInput input:focus {
    border-color: rgba(75, 217, 155, .5) !important;
    box-shadow: 0 0 0 3px rgba(75, 217, 155, .12) !important;
}
html:has(.airsense-dark) .stSelectbox [data-baseweb="select"] > div {
    background: #08110f !important;
    border-color: var(--line) !important;
    color: var(--ink) !important;
}
html:has(.airsense-dark) [data-testid="stPills"] button,
html:has(.airsense-dark) [data-testid="stButtonGroup"] button {
    background: #08110f !important;
    border-color: var(--line) !important;
    color: var(--muted) !important;
}
html:has(.airsense-dark) [data-testid="stPills"] button p,
html:has(.airsense-dark) [data-testid="stButtonGroup"] button p { color: inherit !important; }
html:has(.airsense-dark) [data-testid="stPills"] button[aria-checked="true"],
html:has(.airsense-dark) [data-testid="stButtonGroup"] button[aria-checked="true"],
html:has(.airsense-dark) [data-testid="stButtonGroup"] button[kind="pillsActive"],
html:has(.airsense-dark) [data-testid="stPills"] button[kind="pillsActive"],
html:has(.airsense-dark) [data-testid="stBaseButton-pillsActive"] {
    background: var(--green-soft) !important;
    border-color: rgba(75, 217, 155, .55) !important;
    color: var(--green-deep) !important;
    box-shadow: inset 0 0 0 1px rgba(75, 217, 155, .45);
}

html:has(.airsense-dark) .st-key-chat_dash {
    background:
        radial-gradient(760px circle at var(--glow-x, 50vw) var(--glow-y, 34vh),
            rgba(75, 217, 155, .22), transparent 62%),
        radial-gradient(980px circle at calc(100% - var(--glow-x, 50vw)) calc(100% - var(--glow-y, 34vh)),
            rgba(31, 122, 79, .24), transparent 66%),
        linear-gradient(155deg, #04110b 0%, #06190f 52%, #04100b 100%);
}
html:has(.airsense-dark) .st-key-chat_dash::before {
    background-image: radial-gradient(rgba(150, 220, 190, .16) 1px, transparent 1px);
    opacity: .42;
}
html:has(.airsense-dark) .st-key-chat_shell {
    background: rgba(5, 17, 12, .78);
    border-color: rgba(75, 217, 155, .14);
    box-shadow: 0 32px 90px rgba(0, 0, 0, .58), inset 0 1px 0 rgba(255, 255, 255, .04);
}
html:has(.airsense-dark) .chat-dash-live {
    background: rgba(9, 25, 18, .82);
    border-color: var(--line);
}
html:has(.airsense-dark) .st-key-chat_thread {
    background: rgba(3, 12, 8, .52);
    border-color: var(--line) !important;
}
html:has(.airsense-dark) .st-key-chat_dash [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
    background: rgba(9, 25, 18, .88);
    border-color: var(--line-soft);
    color: var(--ink-soft);
}
html:has(.airsense-dark) .st-key-chat_dash [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"],
html:has(.airsense-dark) .st-key-chat_dash [data-testid="stChatMessage"][data-testid*="user"] [data-testid="stChatMessageContent"] {
    background: rgba(75, 217, 155, .14);
    border-color: rgba(75, 217, 155, .22);
    color: var(--green-deep);
}
html:has(.airsense-dark) .st-key-chat_dash [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #08110f;
    border-color: var(--line);
    color: var(--ink);
}
html:has(.airsense-dark) .st-key-chat_composer [data-testid="stForm"] {
    background: rgba(8, 20, 14, .9) !important;
    border-color: var(--line) !important;
}
html:has(.airsense-dark) .st-key-chat_composer .stTextInput input { color: var(--ink) !important; }
html:has(.airsense-dark) .st-key-chat_thread .stButton button {
    background: rgba(8, 20, 14, .72);
    border-color: var(--line);
    color: var(--muted);
}
html:has(.airsense-dark) .st-key-chat_thread .stButton button:hover {
    background: rgba(75, 217, 155, .12);
    border-color: rgba(75, 217, 155, .3);
    color: var(--green-deep);
}
html:has(.airsense-dark) .st-key-chat_controls .stButton button {
    background: rgba(8, 20, 14, .72);
    border-color: var(--line);
    color: var(--muted);
}
html:has(.airsense-dark) .st-key-chat_close button {
    background: rgba(8, 20, 14, .82) !important;
    border-color: var(--line) !important;
    color: var(--muted) !important;
}
html:has(.airsense-dark) .st-key-chat_dash [data-testid="stExpander"] {
    background: rgba(8, 20, 14, .52) !important;
    border-color: var(--line-soft) !important;
}
html:has(.airsense-dark) .st-key-theme_toggle button {
    background: #08110f;
    border-color: var(--line);
    color: var(--green);
    box-shadow: 0 8px 24px rgba(0, 0, 0, .45);
}
html:has(.airsense-dark) .st-key-theme_toggle button:hover {
    background: var(--green-soft);
    color: var(--green-deep);
}
html:has(.airsense-dark) [data-testid="stCaptionContainer"] { color: var(--muted-2); }
html:has(.airsense-dark) [data-testid="stWidgetLabel"] p { color: var(--muted) !important; }

@media (max-width: 640px) {
    .st-key-theme_toggle { top: .85rem; right: .85rem; }
    .st-key-theme_toggle button { width: 32px; height: 32px; min-height: 32px; font-size: .9rem; }
    .topbar { padding-right: 2.8rem; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: .001ms !important; transition-duration: .001ms !important; }
}
"""
