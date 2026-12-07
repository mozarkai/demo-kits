@module-AUTH
Feature: Account creation, sign-in and sessions

  @TC-117 @REQ-89
  Scenario: TC-117: Account creation with valid details
    Given I am a guest
    When I open the create account form
    And I fill the sign-up form with name "John Doe", email "<unique>" and password "Password123"
    Then the "Create account" button should be enabled
    When I submit the sign-up form
    Then the URL path should be "/dashboard"
    And I should see "Learner"

  @TC-118 @REQ-89
  Scenario: TC-118: Attempt to create account with already registered email
    Given a registered learner exists
    When I open the create account form
    And I fill the sign-up form with name "Jane Doe", email "<registered>" and password "SecurePass123"
    And I submit the sign-up form
    Then the URL path should be "/auth"
    And I should see an error toast containing "already"

  @TC-119 @REQ-2
  Scenario: TC-119: Password '123' shows Weak strength and disables Create Account
    Given I am a guest
    When I open the create account form
    And I fill the sign-up form with name "Asha Menon", email "test@example.com" and password "123"
    Then the password strength should read "Weak"
    And the "Create account" button should be disabled

  @TC-120 @REQ-2
  Scenario: TC-120: Password with only numbers disables Create Account
    Given I am a guest
    When I open the create account form
    And I fill the sign-up form with name "Asha Menon", email "test@example.com" and password "12345678"
    Then the "Create account" button should be disabled

  @TC-121 @REQ-2
  Scenario: TC-121: Password with only letters disables Create Account
    Given I am a guest
    When I open the create account form
    And I fill the sign-up form with name "Asha Menon", email "test@example.com" and password "abcdefgh"
    Then the "Create account" button should be disabled

  @TC-122 @REQ-2
  Scenario: TC-122: Valid password enables Create Account and shows strong strength
    Given I am a guest
    When I open the create account form
    And I fill the sign-up form with name "Asha Menon", email "test@example.com" and password "Password123"
    Then the password strength should read "Strong"
    And the "Create account" button should be enabled

  @TC-125 @REQ-3
  Scenario: TC-125: Successful login with valid credentials
    Given a registered learner exists
    When I open "/"
    And I click "Log in"
    And I log in as the learner
    Then the URL path should be "/dashboard"
    And I should see "Good"

  @TC-111 @REQ-56
  Scenario: TC-111: Display 'ERROR 401 · REF <code>' toast for a 401 API response during login
    Given a registered learner exists
    When I log in as the learner with a wrong password
    Then I should see an error toast containing "ERROR 401 · REF"

  @TC-113 @REQ-56
  Scenario: TC-113: Display specific 'Invalid email or password' toast for incorrect credentials, not generic 401
    Given a registered learner exists
    When I log in as the learner with a wrong password
    Then I should see "Invalid email or password"
    And I should see an error toast containing "Invalid email or password"
    And no toast should contain "ERROR 401 · REF"

  @TC-126 @REQ-4
  Scenario: TC-126: Guest attempts to access Dashboard directly
    Given I am a guest
    When I open "/dashboard"
    Then the URL path should be "/auth"

  @TC-89 @REQ-6
  Scenario: TC-89: Successful logout clears session and redirects to authentication page
    Given a registered learner exists
    When I log in as the learner
    And I log out
    And I open "/dashboard"
    Then the URL path should be "/auth"

  @TC-88 @REQ-6
  Scenario: TC-88: Learner B's dashboard shows only their programs after Learner A logs out
    Given learner A is enrolled in "Full Stack Web Development Bootcamp" and learner B has no enrolments
    When I log in as learner A
    Then I should see "Full Stack Web Development Bootcamp"
    When I log out
    And I log in as learner B
    Then I should see "Nothing on your list yet"
    And the "Enrolled" tile should show "0"
