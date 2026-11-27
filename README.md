## Masab Farooque

Full stack developer in Islamabad. I started freelancing while I was still at university and have done it full time since 2023, mostly for clients in Europe and North America. On Fiverr that's 195+ orders so far, with a 5.0 rating.

Most projects I take on are web apps with something heavier behind them: scrapers that run all day, LLM features, background jobs, payments. I usually build the whole thing, backend and frontend, and set up the server it runs on.

### What I'm working on

[UrlToReel](https://urltoreel.com). You paste a link to a website and it makes 4 short promo videos from that site, using its own headlines, photos and colours. These 4 came out of it:

<a href="https://urltoreel.com"><img src="images/urltoreel-takes.gif" width="712" alt="Four vertical promo videos made by UrlToReel from four demo websites, playing side by side"></a>

I built it and run it myself. Next.js on the front, a Fastify API, BullMQ workers on Redis, Postgres, headless Chrome to capture each page, and a canvas renderer that pipes frames into ffmpeg. It all sits on one DigitalOcean server and deploys on every push.

### Client work

<a href="https://firstdeal.nl"><img src="images/firstdeal.jpg" width="32%" alt="FirstDeal home page"></a> <a href="https://janua-financial-analysis-rho.vercel.app"><img src="images/janua.jpg" width="32%" alt="JANUA Financial dashboard"></a> <a href="https://www.javea-denia-rentals.com"><img src="images/javea.jpg" width="32%" alt="Jávea Dénia Rentals home page"></a>

- [FirstDeal](https://firstdeal.nl) tells car traders in the Netherlands, Belgium and Germany the moment a matching car is listed. Scrapers for Marktplaats, 2dehands and Kleinanzeigen run as separate Celery jobs and send matches to Telegram and email. FastAPI, Postgres, Redis, Next.js, Stripe.
- [JANUA Financial](https://janua-financial-analysis-rho.vercel.app) reads uploaded financial statements with OCR, works out 50+ ratios and an Altman Z-score, and puts it all in a PDF report. FastAPI, Next.js, Postgres.
- [Jávea Dénia Rentals](https://www.javea-denia-rentals.com) handles scooter and e-bike bookings on the Costa Blanca, with Stripe payments, in Spanish and English. Next.js, Express, MongoDB.
- [Hice.AI](https://app.hice.ai) lets managers log hours and pull staff reports by typing a sentence instead of filling in forms. LangChain agents on FastAPI, with Supabase row level security keeping each company's data apart.
- A metadata checker for VerseOne, a music distributor, that catches the spreadsheet mistakes that get releases rejected by Apple Music.

There's also a fair amount of work I can't show because of NDAs.

### Stack

Mostly TypeScript and Python. Next.js and React on the front, FastAPI, NestJS or Fastify behind them, Postgres and Redis for data, Celery or BullMQ for anything slow, Playwright and Puppeteer for scraping, Docker to ship it. Claude or OpenAI when a project actually needs an LLM.

Before client work I made games in Unity, and three of them won awards at national game jams in Pakistan.

### Contact

masabfarooque1122@gmail.com · [masabfarooque.com](https://masabfarooque.com) · [LinkedIn](https://www.linkedin.com/in/masabfarooque/) · [Fiverr](https://www.fiverr.com/p_scribbles) · [Upwork](https://www.upwork.com/freelancers/~0161afa0faf75f976d)
