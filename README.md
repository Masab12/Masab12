<!-- Reading the raw file? Every image here is an SVG drawn by scripts/build_assets.py, in a dark and a light version, with its fonts packed inside. The game is nested <details> tags and the wall is a GitHub Action. No JavaScript anywhere, since GitHub doesn't allow it. -->

<a id="top"></a>

<a href="https://masabfarooque.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg"><img alt="Masab Farooque, full stack engineer in Islamabad. A system diagram of browser, API, queue, workers, storage, Postgres and an LLM, with a note: every box on this sheet, built by me." src="./assets/header-light.svg" width="100%"></picture></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/ledger-dark.svg"><img alt="195+ orders delivered, 100+ clients, 5.0 average rating, full time since 2023, Fiverr Level 2." src="./assets/ledger-light.svg" width="100%"></picture>

Hi, I'm Masab. I build software end to end: the database, the API, the screens people click, the background jobs and the server it all runs on. Clients usually come to me with an idea, or with an app someone else started, and I take it the rest of the way.

I studied Computer Science at COMSATS in Islamabad and started freelancing while I was still a student. Since 2023 it's been my full time job, mostly for clients in Europe, North America and Asia. On Fiverr that adds up to 195+ orders for 100+ clients, with a 5.0 average.

<p align="center">
<a href="#now-shipping"><code>A&nbsp;now&nbsp;shipping</code></a>&nbsp;
<a href="#the-work"><code>B&nbsp;the&nbsp;work</code></a>&nbsp;
<a href="#pick-your-problem"><code>C&nbsp;your&nbsp;problem</code></a>&nbsp;
<a href="#general-notes"><code>D&nbsp;how&nbsp;I&nbsp;work</code></a>&nbsp;
<a href="#the-toolbox"><code>E&nbsp;toolbox</code></a>&nbsp;
<a href="#307-am"><code>F&nbsp;play</code></a>&nbsp;
<a href="#side-quest"><code>G&nbsp;game&nbsp;jams</code></a>&nbsp;
<a href="#the-wall"><code>H&nbsp;the&nbsp;wall</code></a>&nbsp;
<a href="#say-hi"><code>I&nbsp;say&nbsp;hi</code></a>
</p>

<br>

<a id="now-shipping"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-now-shipping-dark.svg"><img alt="A. Now shipping." src="./assets/sec-now-shipping-light.svg" width="100%"></picture>

<a href="https://urltoreel.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/urltoreel-dark.svg"><img alt="UrlToReel. Paste a website link and get 4 short promo videos made from that site. Four phone frames cycle through takes made from demo sites." src="./assets/urltoreel-light.svg" width="100%"></picture></a>

[UrlToReel](https://urltoreel.com) is my own product. You paste a website link, and a few minutes later you have 4 short promo videos made from that site, using its own headlines, photos, prices and colours. You can change any word, colour or scene in the browser before you download one.

I built all of it and I run it day to day: the Next.js site and the in-browser editor, a Fastify API, BullMQ workers on Redis, headless Chrome to record each page, a canvas renderer that feeds frames to ffmpeg, voice-overs, payments and an admin panel. It runs in Docker on a single DigitalOcean server, and every push to main deploys itself.

<details>
<summary><b>How one link turns into 4 videos</b></summary>
<br>

```mermaid
flowchart LR
    A([Website link]) --> B[Capture<br/>headless Chrome]
    B --> C[Plan<br/>LLM picks the lines]
    C --> D[Render<br/>canvas + ffmpeg]
    D --> E([4 takes])
    E --> F[Editor<br/>same engine, in your browser]
    F --> G([HD download])
```

- The page is recorded through a proxy that pins DNS, so nobody can point the browser at a server's internal addresses.
- A language model picks which lines to use, and every line is checked against the page text. If a number isn't on your site, it doesn't end up in your video.
- The editor runs the same rendering code in your browser that the server uses for the HD file, so the preview and the download are drawn by the same code.
- If a worker dies halfway through a render, a sweeper compares the database with the queue and puts the job back.

</details>

<br>

<a id="the-work"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-the-work-dark.svg"><img alt="B. The work." src="./assets/sec-the-work-light.svg" width="100%"></picture>

<a href="https://firstdeal.nl"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/firstdeal-dark.svg"><img alt="FirstDeal. Watches Marktplaats, 2dehands.be and Kleinanzeigen and pings car traders on Telegram the moment a matching car is listed." src="./assets/firstdeal-light.svg" width="100%"></picture></a>

<a href="https://app.hice.ai"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/hice-dark.svg"><img alt="Hice.AI. Staff, hours and reports, run by typing plain sentences." src="./assets/hice-light.svg" width="49%"></picture></a> <a href="https://janua-financial-analysis-rho.vercel.app"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/janua-dark.svg"><img alt="JANUA Financial. Upload statements, get 50+ ratios, an Altman Z-score and a PDF report." src="./assets/janua-light.svg" width="49%"></picture></a>
<a href="https://www.javea-denia-rentals.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/javea-dark.svg"><img alt="Jávea Dénia Rentals. Scooter and e-bike rentals on the Costa Blanca, in Spanish and English." src="./assets/javea-light.svg" width="49%"></picture></a> <a href="#metadata-validator"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/validator-dark.svg"><img alt="Metadata Validator. Catches the mistakes that get music releases rejected by Apple Music." src="./assets/validator-light.svg" width="49%"></picture></a>

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/nda-dark.svg"><img alt="Plus a good number of projects I can't show here, because they're under NDA." src="./assets/nda-light.svg" width="100%"></picture>

<sub>Click a sheet to open the live project. The parts that don't fit on a sheet are in the drawers below.</sub>

<details>
<summary><b>FirstDeal</b> &nbsp;·&nbsp; three marketplaces, one Telegram message</summary>
<br>

```mermaid
flowchart LR
    M1[Marktplaats] --> W[Celery workers<br/>one per marketplace]
    M2[2dehands.be] --> W
    M3[Kleinanzeigen] --> W
    W --> N{Seen it before?}
    N -- yes --> X[skip]
    N -- no --> S{Matches a saved search?}
    S -- yes --> T[Telegram]
    S -- yes --> E[Email]
    W <--> R[(Redis)]
    S <--> P[(PostgreSQL)]
```

Each marketplace gets its own scraper as a Celery job, so one slow site never holds up the other two. New listings are checked against every saved search as they arrive and go out on Telegram and email. Around that sit three Stripe plans, a referral system, an admin panel and a PWA, so it installs on a phone like an app.

</details>

<details>
<summary><b>Hice.AI</b> &nbsp;·&nbsp; what happens after you type a sentence</summary>
<br>

```mermaid
sequenceDiagram
    actor M as Manager
    participant A as LangChain agent
    participant API as FastAPI
    participant DB as Supabase (RLS)
    M->>A: "give Sara 6 hours for Tuesday"
    A->>API: log time: Sara, Tuesday, 6h
    API->>DB: insert, as this company
    DB-->>API: done (other companies' rows aren't visible)
    API-->>M: Sara has 6 hours on Tuesday
```

The agent works out what you meant and maps it to the right database operation, so nobody has to click through forms. Row level security in Supabase keeps each company's data apart inside the database itself. If the app code ever has a bug, Postgres still says no.

</details>

<details>
<summary><b>JANUA Financial</b> &nbsp;·&nbsp; from a PDF to a risk score</summary>
<br>

```mermaid
flowchart TD
    A[Financial statements, PDF] --> B[OCR pulls out the numbers]
    B --> C[Clean up and convert currencies]
    C --> D[50+ ratios and an Altman Z-score]
    D --> E[(Saved per year, for trends)]
    E --> F[PDF report]
```

European clients send statements in more than one currency, so the numbers get cleaned and converted before anything is calculated. Every year is saved, so you can see how a business is trending rather than looking at a single snapshot.

</details>

<details>
<summary><b>Jávea Dénia Rentals</b> &nbsp;·&nbsp; built for people with sand on their phones</summary>
<br>

- Live availability for scooters and e-bikes, online booking and Stripe payments.
- The price per day drops the longer you rent, so a week costs less per day than an afternoon.
- Confirmation emails go out by themselves, and the owner runs the fleet and bookings from an admin dashboard.
- Spanish and English throughout, and built phone first, because that's where nearly every booking comes from.

</details>

<a id="metadata-validator"></a>
<details>
<summary><b>Metadata Validator</b> &nbsp;·&nbsp; so Apple Music stops saying no</summary>
<br>

An internal tool for VerseOne, a music distribution company. Apple rejects releases over small metadata mistakes, and each rejection costs days.

- Takes CSV files or messy Excel exports and works out where the actual data starts.
- Understands iMusician's contributor role format.
- Flags missing fields, bad formatting and duplicates before anything is submitted.
- Fills in the fields it can work out from the rest of the file.

</details>

<br>

<a id="pick-your-problem"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-pick-your-problem-dark.svg"><img alt="C. Pick your problem." src="./assets/sec-pick-your-problem-light.svg" width="100%"></picture>

Open the one that sounds like you. Each button starts an email with the right questions already in it.

<details>
<summary><b>"I have an idea and nothing built yet."</b></summary>
<br>

I'd start with the smallest version someone would pay for. I design the database first, because it's the hardest part to change later, and build the app around it. You get a live link early and watch it grow, instead of waiting for a big reveal at the end.

**Send me:** what it is, who it's for, and the one thing it has to do on day one.<br>
**Closest thing I've built:** FirstDeal and Jávea Dénia Rentals, both taken from nothing to paying users.

<a href="mailto:masabfarooque1122@gmail.com?subject=New%20project%2C%20starting%20from%20scratch&amp;body=Hi%20Masab%2C%0A%0AWhat%20I%20want%20to%20build%3A%0A%0AWho%20it%27s%20for%3A%0A%0AThe%20one%20thing%20it%20must%20do%20on%20day%20one%3A%0A%0ARough%20timeline%3A%0A%0ABudget%20range%3A%0A"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-email-dark.svg"><img alt="Start this email" src="./assets/btn-email-light.svg" height="44"></picture></a>

</details>

<details>
<summary><b>"I have a product and I want AI in it, done properly."</b></summary>
<br>

Most AI features look great in a demo and fall over once people start using them. So I start with your data and the oddest questions your users actually ask, then build the RAG pipeline or agent around that. If a plain search box would do a better job, I'll tell you and save you the money.

**Send me:** what the product does, what you want the AI to do, and a sample of the data it would use.<br>
**Closest thing I've built:** Hice.AI, where sentences turn into database actions, and UrlToReel, where an LLM writes copy that has to stay true to a web page.

<a href="mailto:masabfarooque1122@gmail.com?subject=Adding%20AI%20to%20my%20product&amp;body=Hi%20Masab%2C%0A%0AWhat%20the%20product%20does%3A%0A%0AWhat%20I%20want%20the%20AI%20to%20do%3A%0A%0AWhat%20data%20it%20would%20use%3A%0A%0ARough%20timeline%3A%0A"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-email-dark.svg"><img alt="Start this email" src="./assets/btn-email-light.svg" height="44"></picture></a>

</details>

<details>
<summary><b>"I need data from websites every day, without babysitting it."</b></summary>
<br>

A full browser (Playwright or Puppeteer) for sites built in JavaScript, plain HTML parsing for the simple ones. Then the dull parts that keep it running: retries, removing duplicates, an alert when a site changes its layout, and a proper database at the end instead of a CSV in your downloads folder. We check each site's terms first.

**Send me:** which sites, what data, how often, and where it should end up.<br>
**Closest thing I've built:** FirstDeal scrapes three marketplaces all day, and UrlToReel records any page you hand it.

<a href="mailto:masabfarooque1122@gmail.com?subject=Data%20from%20websites&amp;body=Hi%20Masab%2C%0A%0AWhich%20sites%3A%0A%0AWhat%20data%20I%20need%3A%0A%0AHow%20often%3A%0A%0AWhere%20it%20should%20end%20up%3A%0A"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-email-dark.svg"><img alt="Start this email" src="./assets/btn-email-light.svg" height="44"></picture></a>

</details>

<details>
<summary><b>"Something I have is broken and I need it fixed this week."</b></summary>
<br>

I read the code before I touch anything, tell you in plain words what's actually wrong, fix that, and leave the rest of your code alone. I'll only suggest a rewrite if it truly needs one.

**Send me:** access to the repo, the error, and what it should be doing instead.<br>
**Closest thing I've built:** this comes up a lot. <a href="#307-am">Section F</a> is a small taste.

<a href="mailto:masabfarooque1122@gmail.com?subject=Something%20is%20broken&amp;body=Hi%20Masab%2C%0A%0AWhat%27s%20broken%3A%0A%0AWhat%20it%20should%20do%20instead%3A%0A%0ATech%20stack%3A%0A%0AHow%20soon%20I%20need%20it%3A%0A"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-email-dark.svg"><img alt="Start this email" src="./assets/btn-email-light.svg" height="44"></picture></a>

</details>

<br>

<a id="general-notes"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-general-notes-dark.svg"><img alt="D. General notes." src="./assets/sec-general-notes-light.svg" width="100%"></picture>

1. You talk to me directly. I'm the one writing the code, so nothing gets lost in a handover.
2. You get a live link early and it updates every few days, so you can click around yourself instead of reading status reports.
3. If something is a bad idea, I'll say so before you pay for it, even when that makes the job smaller for me.
4. I write code the next developer can follow, even if that developer is me a year later.
5. I stick around after launch. The first few weeks with users are when most bugs turn up, and I'd rather be there for them.

<sub>I'm on Pakistan time (UTC+5). Europe gets my afternoons, and if you're in the US you'll usually wake up to a reply.</sub>

<br>

<a id="the-toolbox"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-the-toolbox-dark.svg"><img alt="E. The toolbox." src="./assets/sec-the-toolbox-light.svg" width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/toolbox-dark.svg"><img alt="Screens: Next.js, React, TypeScript, Tailwind, Framer Motion. APIs: FastAPI, NestJS, Fastify, Express. Data: PostgreSQL, Supabase, Redis, MongoDB. Slow work: Celery, BullMQ, cron. AI: Claude, OpenAI, LangChain, Hugging Face. The web: Playwright, Puppeteer, Selenium, BeautifulSoup. Shipping: Docker, Caddy, GitHub Actions, Vercel, DigitalOcean." src="./assets/toolbox-light.svg" width="100%"></picture>

<br>

<a id="307-am"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-307-am-dark.svg"><img alt="F. 3:07 am, a short game." src="./assets/sec-307-am-light.svg" width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/incident-dark.svg"><img alt="A chart of alerts per minute that drops to zero at 3:07 am. Zero errors, zero crashes, servers green, zero cars found." src="./assets/incident-light.svg" width="100%"></picture>

A client's car alert system has gone quiet. No errors, no crashes, every server healthy. It has simply stopped finding cars, and you're the one on call. What do you do first?

<details>
<summary><b>A.</b> Restart the server. It worked last time.</summary>
<br>

It's back in 40 seconds. Every dashboard is green, and there are still zero alerts.

You've used up the quiet part of the night proving the server was fine. **Game over.** Close this one and try another path.

</details>

<details>
<summary><b>B.</b> Read the worker logs first.</summary>
<br>

The scraper runs on schedule. Every request comes back 200 OK. Every page parses to zero listings.

So the site is up, you aren't blocked, and your code is convinced the page is empty. Now what?

<blockquote>
<details>
<summary><b>B1.</b> Raise the timeout. Maybe the page is loading slowly.</summary>
<br>

The page was never slow. Now you get zero listings, just a little later. **Game over.**

</details>
<details>
<summary><b>B2.</b> Open the page in Playwright and compare it with yesterday's saved HTML.</summary>
<br>

There it is. The site shipped a redesign overnight, and every class name you were selecting is gone, replaced by generated ones like <code>.x7f2ka</code>.

<blockquote>
<details>
<summary><b>B2a.</b> Update the selectors to the new class names.</summary>
<br>

Alerts come back and you go to bed. Those generated names change on their next deploy, and you're back here on Thursday night. **Fixed, for now.**

</details>
<details>
<summary><b>B2b.</b> Stop parsing the design and read the data underneath it.</summary>
<br>

Most modern sites ship their listings as JSON, either inside the page or from an API the page calls. That changes far less often than the markup does. You switch the parser over and backfill the hour you missed.

Then you add one more check: if any marketplace returns zero listings for 15 minutes, you get a message. **You win.** Next time, the system wakes you up before the client notices.

</details>
</blockquote>
</details>
</blockquote>
</details>

<sub>Keeping scrapers alive looks a lot like this. Most of the work is knowing where to look.</sub>

<br>

<a id="side-quest"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-side-quest-dark.svg"><img alt="G. Side quest." src="./assets/sec-side-quest-light.svg" width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/trophies-dark.svg"><img alt="Three pixel art trophies: Best Mechanics at Rookie Game Jam 2022, picked by Mindstorm Studios for incubation; Runner-Up at Developers Game Jam 2.0; Special Award from Epiphany Games in 2020." src="./assets/trophies-light.svg" width="100%"></picture>

Before client work, I made games in Unity and C#. Three of them won awards at national game jams in Pakistan, and Mindstorm Studios picked the Rookie Game Jam one for incubation. I don't take game work anymore, but jams taught me to get something working before the deadline and make it good after.

<br>

<a id="the-wall"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-the-wall-dark.svg"><img alt="H. The wall." src="./assets/sec-the-wall-light.svg" width="100%"></picture>

Made it this far? Leave your avatar. Press the button, submit the issue as it is, and a bot puts you on the wall within a minute or two, then closes the issue.

<p align="center">
<!-- WALL:START -->
<a href="https://github.com/Masab12" title="Masab12"><img src="https://github.com/Masab12.png?size=88" width="44" height="44" alt="Masab12"></a>
<!-- WALL:END -->
</p>

<p align="center"><a href="https://github.com/Masab12/Masab12/issues/new?title=wall&amp;body=Leave%20this%20as%20it%20is%20and%20press%20Submit.%20Your%20avatar%20goes%20on%20the%20wall%20in%20a%20minute%20or%20two.%0A%0A%28Or%20write%20me%20a%20note%20here.%20I%20read%20them.%29"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-wall-dark.svg"><img alt="Sign the wall" src="./assets/btn-wall-light.svg" height="44"></picture></a></p>

<br>

<a id="say-hi"></a>
<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/sec-say-hi-dark.svg"><img alt="I. Say hi." src="./assets/sec-say-hi-light.svg" width="100%"></picture>

If you need a web app built, AI added to something you already have, or a data pipeline that runs without you watching it, email me at [masabfarooque1122@gmail.com](mailto:masabfarooque1122@gmail.com). Fiverr and Upwork work too, if you'd rather go through them.

<p>
<a href="mailto:masabfarooque1122@gmail.com?subject=Hello%20from%20your%20GitHub"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-email-dark.svg"><img alt="Email" src="./assets/chip-email-light.svg" height="52"></picture></a>
<a href="https://masabfarooque.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-portfolio-dark.svg"><img alt="Portfolio" src="./assets/chip-portfolio-light.svg" height="52"></picture></a>
<a href="https://urltoreel.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-urltoreel-dark.svg"><img alt="UrlToReel" src="./assets/chip-urltoreel-light.svg" height="52"></picture></a>
<a href="https://www.linkedin.com/in/masabfarooque/"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-linkedin-dark.svg"><img alt="LinkedIn" src="./assets/chip-linkedin-light.svg" height="52"></picture></a>
<a href="https://www.fiverr.com/p_scribbles"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-fiverr-dark.svg"><img alt="Fiverr" src="./assets/chip-fiverr-light.svg" height="52"></picture></a>
<a href="https://www.upwork.com/freelancers/~0161afa0faf75f976d"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/chip-upwork-dark.svg"><img alt="Upwork" src="./assets/chip-upwork-light.svg" height="52"></picture></a>
</p>

<br>

<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg"><img alt="Drawn in Islamabad, under the Margalla Hills." src="./assets/footer-light.svg" width="100%"></picture>

<p align="center"><sub><a href="#top">back to the top</a></sub></p>
