# Edu Learning — Product Requirements (v1.1)

- **Application:** Edu Learning (web), build edu-learning-web 2.0.1
- **Target URL:** https://testing.dev.mozark.ai/
- **Explored:** 20 Nov 2026, Chrome 1440×900 and 390×844
- **Method:** Hands-on exploration, network capture and front-end code review
- **Source:** requirements-only cut of the Edu Learning PRD & UI walkthrough (https://claude.ai/artifact/NiSaReqZ5bXBDnxTs7ufe7; Markdown copy in stlc-kit/inputs/prd/edu-learning-prd.md)
- **Slice:** sections 1–3 plus CAT (catalogue) and CHK (checkout) only, for the onboarding scenarios
- **Intended use:** Import into Author Agent → requirements → test cases

> Requirement IDs (FR-*), business rules (BR-*), non-functional requirements (NFR-*), screens (SCR-*) and observed issues (OBS-*) are stable. Use them as external IDs when importing, and keep them in generated test cases for traceability.

## 1. Product overview

Edu Learning is a web app for small, mentor-led online programs in finance, technology, analytics, marketing and management. Learners browse 25 programs, pay once per program (Razorpay, INR), plan a study pace, watch video lessons in a Classroom, take a knowledge-check quiz and earn a verifiable certificate. They can also book 30-minute 1:1 sessions with mentors, join free live events and raise support tickets. Admins manage the catalogue and lesson documents and see analytics.

**In scope for this document:** every guest and learner screen listed in section 4, exercised end to end with one test learner. **Out of scope / not exercised:** the admin console (mapped from code), live Razorpay payments (the server runs in test mode), and actions that would create public records (reviews, mentor bookings, event seats, support tickets, newsletter).

## 2. Personas

| Persona | Who | Goals |
|---|---|---|
| Guest | Anyone not signed in | Browse programs, mentors, events, help centre; read reviews; start sign-up. |
| Learner | Signed-in user, role student | Enrol and pay, plan a study pace, learn in the Classroom, take quizzes, earn certificates, manage orders, wishlist, bookings, tickets and profile. |
| Admin | Signed-in user, role admin | Manage the catalogue, attach lesson PDFs, see analytics and student progress (/admin-upload). |

## 3. Site map

| Route | Page | Access |
|---|---|---|
| `/` | Home | Public |
| `/courses` | Programs catalogue | Public |
| `/courses/:courseId` | Program detail | Public |
| `/mentors` | Mentors directory | Public |
| `/mentors/:mentorId` | Mentor profile and booking | Public; booking needs login |
| `/events` | Live events | Public; registering needs login |
| `/support` | Help centre | Public; tickets need login |
| `/auth` | Log in / Create account | Public |
| `/dashboard` | Learner home | Learner |
| `/profile` | Profile and settings | Learner |
| `/lms` | Classroom: choose a program | Learner |
| `/lms/:courseId` | Classroom player | Learner, enrolled for content |
| `/lms/:courseId/quiz` | Knowledge-check quiz | Learner, enrolled |
| `/payment/:courseId` | Checkout | Learner |
| `/orders` | Orders | Learner |
| `/orders/:orderId` | Invoice | Learner, own orders |
| `/wishlist` | Wishlist | Learner |
| `/certificates` | Certificates | Learner |
| `/certificates/:courseId` | Certificate | Learner, completed |
| `/bookings` | My bookings | Learner |
| `/admin-upload` | Admin console | Admin |
| `*` | 404 page | Public |

## 4. Functional requirements (onboarding slice)

### CAT · Programs catalogue

25 programs in five fields: Finance 5, Technology 6, Analytics 5, Marketing 5, Management 4.

#### FR-CAT-01 (Must)

The catalogue lists every program with number, field, title, mentor, level, description, length, modules, rating with review count, one-time fee and Enroll.

*Basis:* Observed · *Screens:* SCR-05

*Acceptance criteria:*

1. Given /courses, then 25 programs show and the header reads '25 on the board'.

#### FR-CAT-02 (Must)

Category tabs (All, Finance, Technology, Analytics, Marketing, Management) show counts and filter the list.

*Basis:* Observed · *Screens:* SCR-05

*Acceptance criteria:*

1. When Finance is selected, then only the 5 finance programs show.

#### FR-CAT-03 (Must)

Search filters by text and shows the result count with the query and a Clear filters action.

*Basis:* Observed · *Screens:* SCR-06

*Acceptance criteria:*

1. When 'python' is typed, then '02 results for “python”' and two programs show.
2. When Clear filters is pressed, then all 25 return.

#### FR-CAT-04 (Must)

Sort offers Featured, Top rated, Newest, Price low to high and Price high to low.

*Basis:* Observed · *Screens:* SCR-05

*Acceptance criteria:*

1. When Price: low to high is chosen, then fees appear in ascending order.

#### FR-CAT-05 (Should)

When nothing matches, show 'Nothing matches. Try another category, or a shorter search.' with Show everything.

*Basis:* Observed · *Screens:* SCR-07

*Acceptance criteria:*

1. When 'zzzzqqq' is searched, then the empty state shows 00 results.

#### FR-CAT-07 (Must)

Search treats the query as plain text. Special characters such as + # ( ) [ ] * ? . and \ never cause an error; 'C++' returns programs whose text contains 'C++', or the empty state.

*Basis:* Observed · *Screens:* SCR-06, SCR-07

*Acceptance criteria:*

1. When 'C++' is searched, then the page shows results or 'Nothing matches.' and GET /api/courses returns 200.
2. When '(' or '*' is searched, then no error toast appears.

#### FR-CAT-08 (Must)

Leading and trailing spaces in the search box are ignored: 'python ' and ' python' return the same programs as 'python'.

*Basis:* Observed · *Screens:* SCR-06

*Acceptance criteria:*

1. When 'python ' (trailing space) is searched, then the same 2 programs as for 'python' are shown.

#### FR-CAT-06 (Should)

The home page offers a field picker and a programs-by-field preview (three programs and All <field> programs).

*Basis:* Observed · *Screens:* SCR-03

*Acceptance criteria:*

1. When Analytics is chosen and Show my programs pressed, then analytics programs are shown.

### CHK · Checkout, coupons and study plan

Enrolment checkout at /payment/:courseId.

#### FR-CHK-01 (Must)

Checkout shows the program summary, what's included and a receipt card with name for the certificate and receipt email, both prefilled from the account.

*Basis:* Observed · *Screens:* SCR-16

*Acceptance criteria:*

1. Given a learner, then Full name and Email are prefilled and 'Signed in as <email>' shows.

#### FR-CHK-02 (Must)

Plan your pace: presets (Suggested, 1 week, 2 weeks, 1 month, 3 months) or calendar start and end dates. The planner shows days, hours per day and a pace label.

*Basis:* Observed · *Screens:* SCR-16, SCR-17

*Acceptance criteria:*

1. Given Suggested, then the plan is 182 days, about 1 hr a day, 'Relaxed pace'.
2. When 1 week is chosen, then the plan is 7 days and the hours per day are recalculated.

#### FR-CHK-03 (Must)

Have a code? reveals a coupon field. Apply validates against the server and updates the totals; invalid codes show the server's reason.

*Basis:* Observed · *Screens:* SCR-18, SCR-19

*Acceptance criteria:*

1. When BADCODE is applied, then '"BADCODE" isn't a valid coupon code' shows and the total is unchanged.
2. When EDU20 is applied to ₹1,500, then discount ₹300 and total ₹1,200 show.

#### FR-CHK-05 (Must)

Totals list program fee, plan dates, certificate ₹0, coupon discount, taxes ₹0 and Total due; the Pay button shows the amount due.

*Basis:* Observed · *Screens:* SCR-21

*Acceptance criteria:*

1. Given EDU20 on ₹1,500, then the button reads Pay ₹1,200.

#### FR-CHK-05 (Must)

Pay creates an order and opens Razorpay. In test mode (no Razorpay keys on the server) payment is simulated and the learner is enrolled at once; the page says so.

*Basis:* Observed + code · *Screens:* SCR-21, SCR-22

*Acceptance criteria:*

1. Given test mode, when Pay is pressed, then the learner lands on /dashboard enrolled and an order with status Paid exists.
2. Given live mode, then the Razorpay window opens and enrolment happens only after a verified payment.

#### FR-CHK-06 (Must)

A failed or cancelled payment is recorded as Failed with a reason, and the learner is not enrolled.

*Basis:* Code · *Screens:* SCR-41

*Acceptance criteria:*

1. Given the Razorpay window is closed without paying, then the order shows Failed and Enroll is still offered.

### DASH · Learner home

Dashboard at /dashboard.

#### FR-DASH-01 (Must)

Greet the learner by first name with the date, and show Enrolled, Lessons done, Completion and Video content tiles.

*Basis:* Observed · *Screens:* SCR-15, SCR-22

*Acceptance criteria:*

1. Given no enrolments, then all tiles are zero and 'Your first program starts here.' shows.
2. Given one enrolment, then Enrolled 1 and Video content 4.6h show.

#### FR-DASH-02 (Must)

Continue learning shows the next unfinished lesson with progress and Start / Continue.

*Basis:* Observed · *Screens:* SCR-22

*Acceptance criteria:*

1. Given 0 of 12 lessons, then Up next shows M1.1 HTML Basics and Start learning.

#### FR-DASH-03 (Must)

Your programs lists each enrolment with status, enrol date, finish-by date, days left, daily pace, progress and Change plan.

*Basis:* Observed · *Screens:* SCR-22

*Acceptance criteria:*

1. Then 'Finish by Thu 20 May · 182 days left · 1 hr a day to stay on track' shows.

#### FR-DASH-04 (Must)

Change plan opens the study-plan editor; saving updates start and end dates without touching progress.

*Basis:* Observed · *Screens:* SCR-23

*Acceptance criteria:*

1. When new dates are saved, then the program row shows the new finish-by date and progress is unchanged.

#### FR-DASH-05 (Should)

When every program is complete, the home says so and offers Review program.

*Basis:* Observed · *Screens:* SCR-58

*Acceptance criteria:*

1. Given 100% on all enrolments, then 'Every enrolled program is complete.' shows.

