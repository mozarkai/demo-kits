-- Edu Learning test data model (learners, enrolments, payments) for the onboarding kit.
CREATE TABLE learners (
  learner_id   UUID PRIMARY KEY,
  full_name    VARCHAR(80)  NOT NULL,
  email        VARCHAR(120) NOT NULL UNIQUE,
  phone        VARCHAR(15),
  city         VARCHAR(40),
  signup_date  DATE NOT NULL
);
CREATE TABLE enrolments (
  enrolment_id UUID PRIMARY KEY,
  learner_id   UUID NOT NULL REFERENCES learners(learner_id),
  program      VARCHAR(80) NOT NULL,   -- e.g. Full Stack Web Development Bootcamp
  start_date   DATE NOT NULL,
  end_date     DATE NOT NULL,
  progress_pct INT CHECK (progress_pct BETWEEN 0 AND 100)
);
CREATE TABLE payments (
  payment_id   UUID PRIMARY KEY,
  enrolment_id UUID NOT NULL REFERENCES enrolments(enrolment_id),
  amount_inr   NUMERIC(8,2) NOT NULL,
  coupon_code  VARCHAR(20),            -- EDU20, FLASH12, WELCOME100 or empty
  status       VARCHAR(12) NOT NULL    -- paid, refunded, failed
);
