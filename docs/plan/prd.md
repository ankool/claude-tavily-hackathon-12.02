# PRD: Detroit Property Tax Relief Navigator

Status: v1.1, 2026-12-12 (section 12 decisions applied). Track 1, City Hall Decoded. Every number below traces to `docs/research/property-tax-facts.md` (fact ids in brackets). Architecture is in `docs/hld.md`.

## 1. Problem and evidence

Detroit homeowners who fall behind on property tax can lose their home after about three years of delinquency [F1]. Help exists but is a ladder of separate programs run by different offices: the city's HOPE exemption, Wayne County's PAYS plan, and the Gilbert-funded Detroit Tax Relief Fund, which can wipe out the remaining debt without a separate application [P1, G1]. Each step depends on the one before: PAYS requires HOPE approval [P1], and HOPE must be re-filed every year [H1, H21].

Why it matters locally:
- A Detroit News investigation (reported by the Free Press) found 92% of 173,000 homes reviewed were overtaxed, by about $3,800 on average [A3].
- About 13,000 homeowners have had more than $52 million in tax debt erased by the Tax Relief Fund, and about 18,000 owners have used PAYS [G3, P4]. The programs work for people who find them.
- The rules are scattered across city, county and nonprofit pages, and several details conflict or are ambiguous between official pages (PAYS wording [R1], solid waste fee [R8], two Wayne Metro numbers [R9]).
- Deadlines are strict and easy to miss: the 2026 HOPE deadline was Nov 6, 2026 and later applications "will not be accepted" [H14]. Today is Dec 12, 2026, so many residents are in exactly this gap.

Existing help is human: Wayne Metro, UCHC and 11 nonprofit HOPE partners [C2]. I found no Detroit AI tool for this in two searches [C1], which is weak evidence; do not claim "first".

## 2. Users

**Primary:** a Detroit homeowner using it alone, often on a phone, possibly stressed, with limited English or time. **Later:** housing counselors using it to prep appointments (not v1).

**Demo persona, "Denise" (fictional):** east-side owner-occupant, lives with her adult son (household of 2), household income $27,000, savings and other assets about $8,000. She owes 2024 and 2025 taxes and has never filed HOPE. It is Dec 12, 2026 and she missed the Nov 6 deadline.
- Income $27,000 for 2 people falls in the 75% tier (above $26,015, at or below $27,707) [H4]. Assets are under the $12,000 cap [H13].
- Edge case 1: the 2026 deadline has passed [H14], so the plan must pivot to the next window (a 2027 filing, from Jan 1 [H16], heard at the March session, derived March 2, 2027 [H18]).
- Edge case 2: the Treasurer's payment-plans page and its press release word PAYS differently [R1]; the agent shows both side by side, states only the two options, never a reduction percentage, and names the Treasurer to confirm with.
- Edge case 3: her 2024 taxes reach the redemption deadline of **March 31, 2027** [R4, R5, official timeline]. A 2027 HOPE application can only be filed from Jan 1 [H16] and would be decided at the March session [H18], close to or after that date, and PAYS requires HOPE approval [P1]. So the plan must put the Treasurer first: call 313-224-5990 now about payment plans (Stipulated Payment Agreement, Interest Reduction Plan, Distressed Owner/Occupant Extension [P6]) and ask whether anything can still be filed for 2026 [R11]. The agent must not claim HOPE cannot be approved in time; it says it may not be decided before March 31 and tells her to ask.

## 3. Goals and non-goals

**Goals (v1):** screen a household against the HOPE ladder; produce a cited, dated action plan; handle a closed deadline gracefully; make the agent's research and source conflicts visible.

**Non-goals:** submitting or prefilling applications; legal, tax or eligibility decisions; storing personal data; other cities; tenants and renters (route them out politely); the assessment-appeal flow (stretch).

## 4. User stories and acceptance criteria

1. *As a homeowner, I enter household size, annual household income, approximate assets, whether I live in the home, years behind and whether I filed HOPE before, and get a plan in under about 90 seconds.*
   - Accept: HOPE tier computed by code from current published limits, with the tier table's source URL and read date shown.
2. *I see what the agent is doing.* Accept: live steps, each Tavily search or read with its source, appear before the plan.
3. *I get a plan I can act on today.* Accept: ordered steps with dates, a document checklist, who to call with the number and what to say, and a downloadable reminders file.
4. *If a deadline has passed, I am told what to do next.* Accept: no step ever recommends a closed window; if no next window is confirmed, the plan says so and gives the phone number.
5. *If sources disagree, I see both.* Accept: a conflict banner showing each value, source and date; no silent pick.
6. *If it cannot verify something, it says so.* Accept: "cannot confirm" plus the office, never a guess.

## 5. Agent design (behavior)

**The agent decides:** which programs to research for this household (for example, skip PAYS and the Tax Relief Fund if no delinquency); where to look; whether to search or read a full page; when two facts conflict; when to stop and hand off to a human.

**Tools** (details in the HLD): official-domain search; official-page reader that returns only relevant passages; a fact recorder that requires a source URL and a verbatim quote; a conflict flag; an eligibility check that is pure code.

**Hard rule:** Claude extracts thresholds, dates and terms into validated, cited facts. Code does all arithmetic and date logic. The model never decides eligibility itself.

**Failure behavior** (each shows a usable message): Tavily failure (say which program could not be checked); Claude error or refusal (retry or human contact route); max-token or loop cap (partial plan, stated as partial); conflicting or missing sources (show both or "cannot confirm"); closed deadline (next window or "none confirmed").

## 6. Output spec

1. **Screening summary** per program: HOPE tier and basis, PAYS, Detroit Tax Relief Fund, Treasurer payment plans. Each labeled "likely / unlikely / cannot confirm", not "approved".
2. **Action plan** ordered by urgency, with dates and the next open window.
3. **Documents checklist** (from the official list; any gap marked unverified).
4. **Call script** for the right office (number, what to say, what to ask).
5. **Reminders file** (ICS).
6. **Citations** on every claim, an "as of" date, and the line: "This is a screening aid, not a decision. Only the Board of Review and the Treasurer decide."

## 7. Trust, safety, privacy

- Web content is untrusted data; allowlisted official domains only; no tool has side effects.
- Income and household facts stay in session memory, are never logged, and never appear in fixtures (use the synthetic persona).
- Plain language around grade 6 to 8, mobile first, keyboard accessible. English in v1.
- Phrase results as screening. Never promise a tier, a reduction or a timeline.
- The agent never recommends selling the home or contacting cash buyers (those sites are lead generation [C3]).

## 8. Success criteria by judging criterion

| Criterion | What the judge sees |
|---|---|
| Local impact (tiebreaker) | Detroit evidence in the first 15 seconds [A3, G3, P4]; every program, number and office is Detroit/Wayne County specific and sourced |
| It works | Demo path run in a real browser; replay mode; failure messages shown; tests and type checks pass in the repo |
| Real Claude + Tavily | Live tool calls and citations on screen; structured fact extraction; token, credit and cache numbers in the debug panel |
| Originality | Source-conflict detection; "deadline passed, here is the next window" logic; fact-first design with code-computed eligibility |
| Usefulness | A resident can act the same day: dates, documents, call script, reminders |

## 9. Demo script (about 3 minutes)

1. 0:00 to 0:20. Evidence: 92% overtaxed, $52 million erased, a deadline that closes quietly [A3, G3, H14].
2. 0:20 to 0:50. Enter Denise's household. Agent steps stream: search, read the HOPE page, record facts with sources.
3. 0:50 to 1:20. Tier computed by code (75%). Show the tier table source and read date.
4. 1:20 to 1:50. Edge cases: deadline passed, so the plan pivots to the next window; a conflict banner shows the Treasurer's PAYS page and press release side by side [R1].
5. 1:50 to 2:30. The plan: steps, documents, call script, reminders file.
6. 2:30 to 2:50. One safe failure: Tavily error shows "could not check PAYS; call the Treasurer".
7. 2:50 to 3:00. Debug panel (cost, cache hit rate); repo README and tests.

**Fallback:** replay mode with recorded real responses, with the "replaying" banner visible.

## 10. Stretch goals (in order)

1. Spanish, Arabic and Bangla output (Detroit's emergency communications have documented language gaps; also a real fit here).
2. Assessment-appeal helper tied to the March Board of Review.

## 11. Risks

1. **Wrong or stale rules.** Thresholds and terms change yearly and sources conflict. Mitigation: fetch live, cite, show conflicts, label as screening.
2. **Persona realism.** The March 31, 2027 date is derived from the Treasurer's official timeline [R4, R5], not published for Denise's parcel. Mitigation: label it as derived in the demo and confirm with the Treasurer (313-224-5990) before recording.
3. **Live-demo failure** (Tavily, network, Claude). Mitigation: replay fixtures, visible banner, usable error messages.

## 12. Decisions (researched 2026-12-12; veto any of them)

1. **Income input: exact annual household income (number), plus a yes/no for "income fell 20% or more from last year".** Tier cutoffs differ by a few hundred dollars (for example $26,015 vs $27,707 for 2 people [H4]), and the 10% tier needs the 20% rule or a foreclosure threat [H12]. Bands would misclassify. Asset field is a number against the $12,000 cap [H13]. For 8 or more household members return "cannot confirm" [R7].
2. **PAYS terms: resolved from the Treasurer's own press release [R1].** Show the two options (pay in full with an additional 10% reduction, or a 3-year zero-interest plan) and say the Treasurer sets the reduction amount. Never print a reduction percentage. No call needed for the demo; a call is still a good courtesy check for the amount.
3. **Date handling: real clock by default, with an `AS_OF` override pinned to 2026-12-12 for the video and replay fixtures.** Denise's scenario is only true from Nov 7 to Dec 31, 2026: a 2027 filing opens Jan 1, 2027 [H16]. The UI always shows the "as of" date.
4. **Handoffs: yes.** Name the Wayne County Treasurer (313-224-5990), Wayne Metro (866-313-2520 and 313-244-0274 [R9]), UCHC counselors ((313) 725-4560 [H24]), and the Board of Review (313-628-0722). They are the real human help [C2].
5. **Hosting: web app on Vercel; API on Render** (HTTP responses up to 100 minutes [X2], so a 60 to 90 second SSE run is safe), with Cloud Run as the fallback (set the request timeout above the default 5 minutes [X1]). Send an SSE keepalive about every 15 seconds. Use an always-on instance or warm it before recording; I did not verify free-tier behavior. ICS generation: **server-side**, so date logic stays in tested Python.
6. **Persona: keep Denise's edge cases.** The March 31, 2027 date is now backed by the Treasurer's official timeline [R4, R5]. The plan puts the Treasurer first (see edge case 3).

### Still open (cannot be resolved from public pages)

- 2027 HOPE deadline and 2027 form changes [H19]; whether the Detroit Tax Relief Fund is open in 2027 [G4]; the Treasurer's 2027 payment-plan enrollment date [R12]. The agent must say "call to confirm" for each.
- Which solid waste fee figure is right [R8]. The product avoids a figure.
- Whether the Board of Review can still take a new application on Dec 15, 2026 [R11]. The agent tells the user to ask.
