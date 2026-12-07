@module-SUP
Feature: Help centre and profile

  @TC-67 @REQ-70
  Scenario: TC-67: Search for 'refund' displays the refund policy FAQ
    Given I am a guest
    When I open "/"
    And I click "Questions"
    And I search the help articles for "refund"
    Then I should see "Can I get a refund?"
    And 1 FAQ answer should be listed

  @TC-72 @REQ-70
  Scenario: TC-72: Search for a non-matching term displays no results
    Given I am a guest
    When I open "/"
    And I click "Questions"
    And I search the help articles for "nonexistentquery123"
    Then I should see "No results found"

  @TC-76 @REQ-72
  Scenario: TC-76: Submit form with empty Name field
    Given I am a guest
    When I open "/support"
    And I fill the contact form with name "", email "test@example.com", topic "Something else", subject "Valid Subject for Test" and message "This is a test message for the contact us form validation."
    And I send the contact form
    Then I should see "required"

  @TC-74 @REQ-72
  Scenario: TC-74: Submit form with subject less than 5 characters
    Given I am a guest
    When I open "/support"
    And I fill the contact form with name "Test User", email "test@example.com", topic "Something else", subject "Hi" and message "This is a test message for the contact us form validation."
    And I send the contact form
    Then I should see "Subject must be 5–120 characters."

  @TC-80 @REQ-72
  Scenario: TC-80: Submit form with message less than 20 characters
    Given I am a guest
    When I open "/support"
    And I fill the contact form with name "Test User", email "test@example.com", topic "Something else", subject "Valid Subject for Test" and message "Short message."
    And I send the contact form
    Then I should see "at least 20 characters"

  @TC-83 @REQ-76
  Scenario: TC-83: Attempt to change password with new password too short and confirmation mismatch
    Given I am signed in as a new learner
    When I open "/profile"
    And I fill the change password form with current "<current>", new "abc" and confirm "abd"
    Then I should see "Too short"
    And I should see "match yet"

  @TC-87 @REQ-76
  Scenario: TC-87: Attempt to change password with new password and confirmation mismatch
    Given I am signed in as a new learner
    When I open "/profile"
    And I fill the change password form with current "<current>", new "ValidPass1" and confirm "ValidPass2"
    Then I should see "match"
