# Edu Learning — Product Requirements (v1.1)

- **Application:** Edu Learning (web), build edu-learning-web 2.0.1
- **Target URL:** https://testing.dev.mozark.ai/
- **Explored:** 20 Nov 2026, Chrome 1440×900 and 390×844
- **Method:** Hands-on exploration, network capture and front-end code review
- **Source:** requirements-only cut of the Edu Learning PRD & UI walkthrough (https://claude.ai/artifact/NiSaReqZ5bXBDnxTs7ufe7; Markdown copy in stlc-kit/inputs/prd/edu-learning-prd.md)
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

## 4. Functional requirements

### GEN · Global shell and navigation

Header, footer, theme, offers bar, errors and responsive layout shared by every page.

#### FR-GEN-01 (Must)

The public header shows Programs, Mentors, Live events, Method, Questions, Log in and Start learning. When signed in, Log in and Start learning are replaced by My desk →, which opens /dashboard for learners and /admin-upload for admins.

*Basis:* Observed · *Screens:* SCR-01, SCR-08

*Acceptance criteria:*

1. Given a guest, when any public page loads, then the header shows Log in and Start learning.
2. Given a signed-in learner, when a public page loads, then the header shows My desk → linking to /dashboard.

#### FR-GEN-02 (Must)

A theme toggle switches between dark (default) and light, applies to every page, and is remembered in the browser.

*Basis:* Observed · *Screens:* SCR-01, SCR-02

*Acceptance criteria:*

1. Given dark theme, when the user selects light, then all surfaces switch to the light palette.
2. Given the user chose light, when they reload or open another page, then light is kept.

#### FR-GEN-03 (Should)

An offer bar lists active public coupons (code and headline). On public pages tapping a chip copies the code; on checkout it applies the code.

*Basis:* Observed · *Screens:* SCR-01, SCR-20

*Acceptance criteria:*

1. Given the offer bar, when the user taps EDU20 on a public page, then a toast says the code was copied.
2. Given checkout, when the user taps WELCOME100, then the coupon is validated and applied to the total.

#### FR-GEN-04 (Must)

Unknown routes show a 404 page that echoes the requested path and offers Back to home and Browse programs.

*Basis:* Observed · *Screens:* SCR-59

*Acceptance criteria:*

1. Given /no-such-page, when it loads, then '404 Page not found' shows the path and both actions.

#### FR-GEN-05 (Must)

Signed-in pages use a side navigation with the user's initials, name, role and Log out.

*Basis:* Observed · *Screens:* SCR-15, SCR-41

*Acceptance criteria:*

1. Given a learner on /orders, then the side nav shows Home, Classroom, Wishlist, Orders, Certificates, My bookings, Profile, Support and Log out.
2. When Log out is selected, then the session is cleared and /auth is shown.

#### FR-GEN-06 (Must)

API failures show a toast that explains the problem; HTTP errors include the status and a reference code.

*Basis:* Observed · *Screens:* SCR-10, SCR-12

*Acceptance criteria:*

1. Given the API is unreachable, when an action is taken, then the toast reads 'Can't reach the server. Check your connection and try again.'
2. Given a 401 on login, then the toast shows 'ERROR 401 · REF <code>'.

#### FR-GEN-07 (Should)

The footer offers program categories, learning links, help links, contact email and a newsletter sign-up that requires a valid email.

*Basis:* Observed + code

*Acceptance criteria:*

1. Given the footer, when Subscribe is pressed with an empty email, then the browser asks the user to fill in the field.
2. Every footer link opens an existing page (see OBS-01).

#### FR-GEN-08 (Must)

Every page is usable at phone width (390 px) without horizontal scrolling; the header collapses into a Menu button.

*Basis:* Observed · *Screens:* SCR-60, SCR-61

*Acceptance criteria:*

1. Given a 390 px viewport, when Home or a program page loads, then content is single-column and nothing scrolls sideways.

### AUTH · Account and sign-in

Email and password accounts with JWT sessions.

#### FR-AUTH-01 (Must)

A guest can create an account with full name, email and password.

*Basis:* Observed · *Screens:* SCR-13

*Acceptance criteria:*

1. Given valid details, when Create account is pressed, then the account is created with role student and the user lands on /dashboard signed in.
2. Given an email already registered, then an error is shown and no account is created.

#### FR-AUTH-02 (Must)

Passwords need 8+ characters with at least one letter and one number. A live checklist and strength meter show progress, and Create account stays disabled until all fields are valid.

*Basis:* Observed · *Screens:* SCR-14

*Acceptance criteria:*

1. Given password '123', then the meter shows Weak, the checklist marks the unmet rules and Create account is disabled.

#### FR-AUTH-03 (Must)

A registered user can log in with email and password.

*Basis:* Observed · *Screens:* SCR-11, SCR-12

*Acceptance criteria:*

1. Given valid credentials, when Log in is pressed, then the user lands on /dashboard.
2. Given a wrong password, then 'Invalid email or password' shows inline and as a toast, and the user stays on /auth.

#### FR-AUTH-04 (Must)

Learner pages require a session. A guest who opens one is sent to /auth.

*Basis:* Observed · *Screens:* SCR-11

*Acceptance criteria:*

1. Given a guest, when /dashboard is opened, then /auth is shown.

#### FR-AUTH-05 (Must)

When the API answers 401 on an authenticated call, the app tells the user 'Your session has expired. Please log in again.' and opens /auth.

*Basis:* Code

*Acceptance criteria:*

1. Given an expired token, when any learner API call returns 401, then the message is shown and the user is redirected to /auth.

#### FR-AUTH-08 (Must)

Log out removes the session and every piece of the previous user's data from the browser. Another user who then signs in on the same browser sees only their own programs, wishlist, orders and certificates.

*Basis:* Observed · *Screens:* SCR-15

*Acceptance criteria:*

1. Given learner A logged out, when learner B logs in on the same browser, then the dashboard shows only B's programs.
2. When Log out is pressed, then token and user data are cleared and /dashboard redirects to /auth.

#### FR-AUTH-06 (Should)

Show / Hide toggles password visibility on login, sign-up and change-password.

*Basis:* Observed · *Screens:* SCR-11

*Acceptance criteria:*

1. When Show is pressed, then the password text is visible and the button reads Hide.

#### FR-AUTH-07 (Could)

Forgot password? leads to the help centre (there is no self-service reset).

*Basis:* Observed · *Screens:* SCR-11

*Acceptance criteria:*

1. When Forgot password? is selected, then /support opens.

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

### CRS · Program detail

One page per program at /courses/:courseId.

#### FR-CRS-01 (Must)

Show field, level, language, title, description, star rating with review count, mentor, duration, lesson count and total video time, level and one-time fee.

*Basis:* Observed · *Screens:* SCR-08

*Acceptance criteria:*

1. Given Full Stack Web Development Bootcamp, then it shows 4.5 (4 reviews), Rajesh Kumar, 6 Months, 12 · 4 h 35 min, Beginner, ₹1,500.

#### FR-CRS-02 (Must)

The syllabus lists modules with lesson count and duration; each module expands to its lessons with durations. Expand all opens every module.

*Basis:* Observed · *Screens:* SCR-08

*Acceptance criteria:*

1. When module 02 is expanded, then its 4 lessons and durations show.

#### FR-CRS-03 (Must)

Enroll opens checkout for a signed-in learner, and asks a guest to log in first. Once enrolled, the panel shows 'You're enrolled' and Go to classroom.

*Basis:* Observed + code · *Screens:* SCR-08

*Acceptance criteria:*

1. Given an enrolled learner, then Enroll is replaced by Go to classroom.

#### FR-CRS-04 (Must)

Reviews show the average, 5★–1★ distribution and the list (name, date, stars, text). Only enrolled learners can write a review; others see why.

*Basis:* Observed · *Screens:* SCR-08

*Acceptance criteria:*

1. Given a guest, then 'Took this program? Log in to leave a review.' shows.
2. Given a signed-in, not-enrolled learner, then 'Reviews come from enrolled learners only' shows.

#### FR-CRS-05 (Should)

Show What you get, Skills, Your mentor and three related programs from the same field.

*Basis:* Observed · *Screens:* SCR-08

*Acceptance criteria:*

1. Then 'Pairs well with' lists three other Technology programs.

### WISH · Wishlist

Saved programs per learner, stored on the server.

#### FR-WISH-01 (Must)

Save on a program adds it to the wishlist and turns into Saved; selecting it again removes it.

*Basis:* Observed + code · *Screens:* SCR-09

*Acceptance criteria:*

1. When Save is pressed, then the toast reads 'Saved to wishlist' and the button reads Saved.

#### FR-WISH-02 (Must)

The wishlist page shows count, combined fee, most recent first, and Enroll and Remove per item; an empty wishlist explains how to add items.

*Basis:* Observed · *Screens:* SCR-44

*Acceptance criteria:*

1. Given one saved program at ₹1,500, then Saved programs 01 and Combined fee ₹1,500 show.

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

### LMS · Classroom

Video lessons, tabs and progress at /lms and /lms/:courseId.

#### FR-LMS-01 (Must)

/lms lists programs to enter. A learner who is not enrolled sees the outline but no content, with price, Enroll now and View course details.

*Basis:* Observed · *Screens:* SCR-24

*Acceptance criteria:*

1. Given a non-enrolled learner on /lms/:id, then 'This room is reserved.' and the price show.

#### FR-LMS-02 (Must)

An enrolled learner sees the outline (modules, lessons, durations, done ticks), the video player with module, lesson and duration, and Previous / Up next navigation.

*Basis:* Observed · *Screens:* SCR-25

*Acceptance criteria:*

1. Given an enrolled learner, then lesson M01 · L01 plays and Previous is disabled on the first lesson.

#### FR-LMS-03 (Must)

Lesson videos play for enrolled learners.

*Basis:* Observed · *Screens:* SCR-25

*Acceptance criteria:*

1. Given any lesson, then the video plays without a sign-in or 'private video' message (see OBS-02).

#### FR-LMS-04 (Must)

Completing a lesson records progress on the server, ticks it in the outline, updates the % and shows a 'Lesson complete' toast. Progress survives reloads and devices.

*Basis:* Observed · *Screens:* SCR-26, SCR-29

*Acceptance criteria:*

1. When a lesson is completed, then the toast shows the new %, e.g. 8% after 1 of 12.
2. When the page is reloaded, then the same lessons are ticked.

#### FR-LMS-05 (Must)

Tabs: Overview, Resources, AI summary, Faculty, FAQ.

*Basis:* Observed · *Screens:* SCR-27, SCR-28

*Acceptance criteria:*

1. When each tab is selected, then its content shows and the tab is marked active.

#### FR-LMS-06 (Should)

AI summary generates a short digest of the lesson's PDF (Summarise / Regenerate). Lessons without a document say so.

*Basis:* Observed + code · *Screens:* SCR-27

*Acceptance criteria:*

1. Given a lesson with no document, then 'This lesson has no document to summarise.' shows.
2. Given a lesson with a PDF, when Summarise is pressed, then a loading state and then a summary appear.

#### FR-LMS-07 (Must)

At 100% the classroom offers Get your certificate.

*Basis:* Observed · *Screens:* SCR-29

*Acceptance criteria:*

1. Given 12 of 12 lessons, then 100% done and Get your certificate show.

### QUIZ · Knowledge-check quiz

One quiz per program at /lms/:courseId/quiz.

#### FR-QUIZ-01 (Must)

Only enrolled learners can take the quiz; others see a locked state.

*Basis:* Observed · *Screens:* SCR-30

*Acceptance criteria:*

1. Given a non-enrolled learner, then 'This quiz is locked' and View program show.

#### FR-QUIZ-02 (Must)

The intro shows number of questions, pass mark, attempts and best score, plus the rules.

*Basis:* Observed · *Screens:* SCR-31

*Acceptance criteria:*

1. Then Questions 05, Pass mark 60%, Attempts 00 and Best score — show before any attempt.

#### FR-QUIZ-03 (Must)

One question per screen with progress. Single-choice and select-all-that-apply questions are supported; Next stays disabled until an answer is given. Keys 1–4 pick, Enter continues.

*Basis:* Observed · *Screens:* SCR-32, SCR-33

*Acceptance criteria:*

1. Given Q1, then Next is disabled until an option is chosen.
2. Given a multi-select question, then a counter shows how many options are selected.

#### FR-QUIZ-04 (Must)

Before submitting, the learner reviews all answers and can change any of them.

*Basis:* Observed · *Screens:* SCR-34

*Acceptance criteria:*

1. When Review answers is reached, then each question has Change and the page has Submit answers.

#### FR-QUIZ-05 (Must)

Scoring happens on the server. A multi-select answer is correct only with every right option and nothing extra. Pass is score ≥ pass mark.

*Basis:* Observed · *Screens:* SCR-35

*Acceptance criteria:*

1. Given 4 of 5 correct, then 80% and Passed show.
2. Given React and Vue chosen for the frameworks question, then it is marked correct.

#### FR-QUIZ-06 (Must)

Results show per-question correctness, the learner's answer, the correct answer and an explanation. Retake is unlimited and the intro keeps attempts and best score.

*Basis:* Observed · *Screens:* SCR-35, SCR-36

*Acceptance criteria:*

1. After one attempt at 80%, then Attempts 01, Best score 80% and 'Passed · <date>' show.

#### FR-QUIZ-07 (Must)

Correct answers are never sent to the browser before submission.

*Basis:* API check

*Acceptance criteria:*

1. Given GET /api/quizzes/course/:id, then the payload contains questions and options only.

### CERT · Certificates

Issued automatically when every lesson in a program is complete.

#### FR-CERT-01 (Must)

Certificates page shows Earned, In progress and Closest tiles, a Ready to share list and an Almost there list with progress and Continue.

*Basis:* Observed · *Screens:* SCR-37, SCR-38

*Acceptance criteria:*

1. Given one program at 0%, then In progress 01 and the program show under Almost there.

#### FR-CERT-02 (Must)

When all lessons are complete, a certificate is issued with a unique ID (format EDU-XXXX-XXXX) and issue date.

*Basis:* Observed · *Screens:* SCR-38

*Acceptance criteria:*

1. Given 12 of 12 lessons, then /certificates lists the program with an ID like EDU-3GA7-G5JZ.

#### FR-CERT-03 (Must)

The certificate page shows learner name, program, field, length, video hours, lead mentor, issue date and verification ID, with Print / Save as PDF.

*Basis:* Observed · *Screens:* SCR-39

*Acceptance criteria:*

1. Then 'This is to certify that <name> has successfully completed every lesson of <program>' shows.

#### FR-CERT-04 (Must)

A learner who is not enrolled or not finished cannot open a certificate.

*Basis:* Observed · *Screens:* SCR-40

*Acceptance criteria:*

1. Given a non-enrolled learner on /certificates/:id, then 'Certificate unavailable' shows.

### ORD · Orders and invoices

Purchase history at /orders.

#### FR-ORD-01 (Must)

Orders list every checkout (paid, pending, failed) with filters and counts, program, order ID, date and time, coupon, amount paid with original price struck through, status and View invoice. Five per page.

*Basis:* Observed · *Screens:* SCR-41

*Acceptance criteria:*

1. Given one paid order, then All 1, Paid 1 and a row with EDU20, ₹1,200 and ₹1,500 show.

#### FR-ORD-02 (Must)

The invoice shows invoice number, Paid in full, order number and date, billed-to, payment ID, line items (program with study plan and mentor, certificate ₹0), subtotal, coupon discount, taxes and total paid.

*Basis:* Observed · *Screens:* SCR-42

*Acceptance criteria:*

1. Given the EDU20 order, then Subtotal ₹1,500, Coupon discount (EDU20) −₹300 and Total paid ₹1,200 show.

#### FR-ORD-03 (Must)

An unknown or someone else's order ID shows a not-found state.

*Basis:* Observed · *Screens:* SCR-43

*Acceptance criteria:*

1. Given /orders/order_doesnotexist, then 'We couldn't find that order.' shows.

### MENT · Mentors and 1:1 sessions

Eight mentors offering 30-minute video calls, priced or free intro.

#### FR-MENT-01 (Must)

The directory supports search, field filter and sort (Recommended, Highest rated, Price low to high, Price high to low, Most experienced). Each card shows rating, reviews, years, expertise, languages, price or Free intro and the next free slot.

*Basis:* Observed · *Screens:* SCR-45

*Acceptance criteria:*

1. When Technology is selected, then only technology mentors show.

#### FR-MENT-02 (Must)

The mentor profile shows rating, experience, city, sessions run, about, highlights, expertise, good-for topics and languages.

*Basis:* Observed · *Screens:* SCR-46

*Acceptance criteria:*

1. Given Meera Iyer, then ★5.0 (77 reviews), 15 yrs, Chennai and 178 sessions show.

#### FR-MENT-03 (Must)

Booking: pick a date (14 days shown with open-slot counts), pick a time (taken slots struck out), choose a topic and add optional notes (max 1,000 characters). Times are IST.

*Basis:* Observed · *Screens:* SCR-46, SCR-47

*Acceptance criteria:*

1. Given Sat 21 Nov, then 9:00 AM and 11:30 AM show as Taken and cannot be chosen.
2. Given no topic, then Review booking is not available.

#### FR-MENT-04 (Must)

Review booking shows a confirmation step (mentor, date, time range, topic, note, price) with Back and Confirm booking. Confirming creates the booking and it appears in My bookings.

*Basis:* Observed + code · *Screens:* SCR-48, SCR-49

*Acceptance criteria:*

1. When Confirm booking is pressed, then the booking is listed under Upcoming sessions.

#### FR-MENT-05 (Must)

My bookings shows upcoming sessions, upcoming events and mentor time booked, with tabs and empty states.

*Basis:* Observed · *Screens:* SCR-49

*Acceptance criteria:*

1. Given no bookings, then 'No upcoming sessions.' and Find a mentor show.

### EVT · Live events

Free online workshops, AMAs and webinars.

#### FR-EVT-01 (Must)

Upcoming and Past tabs with topic filters. Each event shows date, format, field, level, time range in IST, duration, description, host, attendance or seats and Details & agenda.

*Basis:* Observed · *Screens:* SCR-50, SCR-51

*Acceptance criteria:*

1. Given Past, then ended events show attendance, e.g. '168 attended'.

#### FR-EVT-02 (Must)

When nothing is scheduled, show 'Nothing else scheduled. New sessions are added every week'.

*Basis:* Observed · *Screens:* SCR-50

*Acceptance criteria:*

1. Given no upcoming events, then the empty state shows.

#### FR-EVT-03 (Should)

Signed-in learners can save a seat for an upcoming event and cancel it; saved seats appear in My bookings.

*Basis:* Code · *Screens:* SCR-49

*Acceptance criteria:*

1. When a seat is saved, then the event shows under My bookings › Events.

### SUP · Help centre and tickets

FAQs and support tickets at /support.

#### FR-SUP-01 (Must)

Search and quick topics (Refund, Coupon, Certificate, Password, Study plan) filter the 10 FAQs.

*Basis:* Observed · *Screens:* SCR-52, SCR-53

*Acceptance criteria:*

1. When 'refund' is searched, then one answer (the refund policy) shows.

#### FR-SUP-02 (Must)

Contact us takes name, email, topic, optional order ID, subject and message (counter to 2,000).

*Basis:* Observed · *Screens:* SCR-54

*Acceptance criteria:*

1. Given an empty form, when Send message is pressed, then each required field shows its own error.

#### FR-SUP-03 (Must)

Validation: name required; valid email; topic required; subject 5–120 characters; message at least 20 characters.

*Basis:* Observed · *Screens:* SCR-54

*Acceptance criteria:*

1. Given subject 'Hi', then 'Subject must be 5–120 characters.' shows.

#### FR-SUP-04 (Must)

Signed-in learners have name and email filled from the account and see Your tickets with their conversations.

*Basis:* Observed · *Screens:* SCR-55

*Acceptance criteria:*

1. Given a learner, then 'We'll reply to <email>.' and Your tickets show.

### PROF · Profile and settings

Account details at /profile.

#### FR-PROF-01 (Must)

Personal details show full name, email, phone and bio, editable via Edit.

*Basis:* Observed · *Screens:* SCR-56

*Acceptance criteria:*

1. When Edit is pressed, then the fields become editable with Save and Cancel.

#### FR-PROF-02 (Should)

Email notification toggles: Course updates, Offers & promotions, Weekly digest.

*Basis:* Observed + code · *Screens:* SCR-56

*Acceptance criteria:*

1. When a toggle is changed, then the setting persists after reload.

#### FR-PROF-03 (Must)

Change password needs current password, a new password meeting the rules and a matching confirmation.

*Basis:* Observed · *Screens:* SCR-57

*Acceptance criteria:*

1. Given new 'abc' and confirm 'abd', then 'Too short' and 'Passwords don't match yet' show and nothing is saved.

#### FR-PROF-04 (Should)

An account summary shows member since and programs enrolled, with links to order history and certificates.

*Basis:* Observed · *Screens:* SCR-56

*Acceptance criteria:*

1. Then 'Member since November 2026' shows.

### ADM · Admin console

At /admin-upload, for role admin. Mapped from the application code; not exercised (no admin account).

#### FR-ADM-01 (Must)

Only admins can open the console or call admin APIs.

*Basis:* API check + code

*Acceptance criteria:*

1. Given a learner, when /admin-upload is opened, then /dashboard is shown.
2. Given a learner token, when GET /api/admin/analytics is called, then 403 'Access denied. Admin privileges required.' is returned.

#### FR-ADM-02 (Must)

Catalogue: list, create, edit and delete programs. Required: title, description, price (₹), category. Optional: instructor, duration, thumbnail URL, syllabus.

*Basis:* Code

*Acceptance criteria:*

1. Given a new program with required fields, when saved, then it appears in /courses.

#### FR-ADM-03 (Must)

Lesson documents: pick course, module and lesson and upload a PDF of up to 10 MB.

*Basis:* Code

*Acceptance criteria:*

1. Given a 12 MB PDF, then the upload is rejected with a message.
2. Given missing fields, then 'Please fill all fields and select a file' shows.

#### FR-ADM-04 (Should)

Analytics: students, enrolments, revenue, most enrolled (top 5), completion by course, recently registered and enrolments over the last 7 days, with Refresh.

*Basis:* Code

*Acceptance criteria:*

1. When Refresh analytics is pressed, then the latest numbers load.

#### FR-ADM-05 (Should)

Student progress: each student's enrolments and average completion.

*Basis:* Code

*Acceptance criteria:*

1. Then each row shows student, enrolled count and average completion.

## 5. Business rules

| ID | Area | Rule |
|---|---|---|
| BR-01 | Pricing | Every program has a single one-time fee in INR. Certificate and lifetime access are included at ₹0. Taxes show as ₹0; amounts are inclusive of taxes. |
| BR-02 | Coupons | EDU20: 20% off, capped at ₹600, no minimum. FLASH12: 12.5% off, no cap. WELCOME100: ₹100 flat, minimum order ₹1,000. One coupon per order. Codes are validated by the server against the course. |
| BR-03 | Coupons | Unknown codes return COUPON_UNKNOWN with the message '"<CODE>" isn't a valid coupon code'. |
| BR-04 | Payment | The server computes the payable amount; the client-sent amount is not trusted (client sent 1500 with EDU20, server charged 1200). |
| BR-05 | Payment | Without Razorpay keys the server runs in test mode: orders get test_order_* IDs and verification is simulated. Test mode must never be on in production. |
| BR-06 | Study plan | Default plan is 182 days. Presets: 1 week, 2 weeks, 1 month, 3 months. Hours per day = program study hours ÷ days. The plan can be changed later without affecting progress. |
| BR-07 | Progress | Completion % = completed lessons ÷ total lessons, rounded (1 of 12 = 8%, 11 of 12 = 92%). Progress is stored per enrolment on the server. |
| BR-08 | Certificate | A certificate is issued once every lesson in the program is complete. Passing the quiz is not required. The certificate ID is unique and quoted for verification. |
| BR-09 | Quiz | 5 questions, pass mark 60%, unlimited retakes, best score kept. A multi-select is correct only with all right options and no extra ones. |
| BR-10 | Reviews | Only enrolled learners may review a program. |
| BR-11 | Refunds | Full refund within 7 days of purchase if less than 20% of the program is finished, to the original payment method, in 5–7 working days, requested via a support ticket. |
| BR-12 | Mentor sessions | 30 minutes on video, times in IST. The joining link is emailed one hour before. Free cancellation up to 12 hours before. |
| BR-13 | Session | JWT lifetime is 7 days. A 401 from the API ends the session in the browser. |
| BR-14 | Roles | student and admin. Admin APIs return 403 for students; learner APIs return 401 without a token. |
| BR-15 | Limits | Password 8+ characters with a letter and a number. Mentor notes ≤ 1,000 characters. Support message 20–2,000 characters; subject 5–120. Lesson PDF ≤ 10 MB. |

## 6. Non-functional requirements

| ID | Area | Requirement |
|---|---|---|
| NFR-01 | Security | Every learner API derives the user from the token. Requests that carry another user's userId (progress, create-order, verify-payment) must be rejected or ignored. |
| NFR-02 | Security | Admin endpoints return 403 for non-admins; learner endpoints return 401 without a token (verified). |
| NFR-03 | Security | Quiz answers and explanations are only returned after submission (verified). |
| NFR-04 | Security | Payment verification checks the Razorpay signature in live mode; test signatures are accepted only in test mode. |
| NFR-05 | Usability | Dark and light themes; keyboard support in the quiz (1–4, Enter); visible focus; toasts announced to screen readers (aria-live). |
| NFR-06 | Responsive | All pages work at 390 px and 1440 px without horizontal scroll. |
| NFR-07 | Observability | The web app sends OpenTelemetry traces and logs (service edu-learning-web 2.0.1) to /v1/traces and /v1/logs on the same host. Errors carry a reference code shown to the user. |
| NFR-08 | Localisation | Currency INR (₹, Indian digit grouping). Mentor and event times in IST. Dates as '20 Nov 2026'. |
