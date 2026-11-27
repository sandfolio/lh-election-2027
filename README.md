# UP Election 2027 — Live Hindustan (Khabar DS)

Single-file prototype of the Uttar Pradesh Assembly Election 2027 hub for livehindustan.com.

## Open
Open `index.html` in any modern browser. Everything (CSS, JS, illustrations, party logos, LH logo) is inside the file.
Only the fonts load from Google Fonts: **Noto Sans Devanagari** (Hindi) + **Noto Sans** (Latin + numbers). Offline, the browser falls back to its default sans-serif.

## Sections (home)
Breaking ticker · Hero + stats · Page tabs · Top news · Constituency map (state stats / seat view) · जनता की राय (report card, poll, rate widget) · जनता की आवाज · मेरी सीट · प्रमुख सीटें · चर्चित उम्मीदवार · प्रमुख दल · घोषणापत्र तुलना · चुनाव कार्यक्रम · खबरें · वीडियो · राजनीति की और खबरें

Inner pages (hash routes): `#/elections/assembly/uttar-pradesh/2027/{constituencies|candidates|parties|manifestos|schedule|nominations|search}/`

## Before going live — replace sample content
- Breaking-ticker headlines, Top news, खबरें, राजनीति की और खबरें: sample stories, all linking to the LH UP news page.
- Candidates, sitting MLAs, seat-level results, ratings, poll numbers, comments, manifesto pledges, 2027 schedule: **sample / illustrative data**.
- AAP 2022 vote share (0.38%) should be verified against ECI.
- BSP has no logo image yet (shows 🐘 fallback).
- Reader actions (follow, rate, vote, like/dislike, comments) are stored in the reader's browser (localStorage) only — wire to a backend for production.

## Rebuild (developers)
`build/` contains the generator used to produce `index.html` from the original HT prototype:
- `build.py` — main build (Khabar DS tokens, LH header/footer snippets, Hindi copy, all UI changes)
- `i18n.py` — English → Hindi strings
- `party_logos.json`, `lh_logo.txt` — embedded images
- `gray_bump.py` / `gray_bump.css` — +2px on grey text (regenerate with `NO_GRAY=1` build first)

Paths inside the scripts point to the original working environment; adjust before re-running.
