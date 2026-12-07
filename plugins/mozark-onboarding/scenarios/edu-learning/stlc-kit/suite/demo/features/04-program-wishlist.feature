@module-CRS
Feature: Program detail and wishlist

  @TC-148 @REQ-18
  Scenario: TC-148: Display of all details for Full Stack Web Development Bootcamp
    Given I am a guest
    When I open "/"
    And I click "Browse programs"
    And I click "Full Stack Web Development Bootcamp"
    Then I should see "Technology"
    And I should see "Beginner"
    And I should see "English"
    And I should see "(4 reviews)"
    And I should see "Rajesh Kumar"
    And I should see "6 Months"
    And I should see "12 • 4 h 35 min"
    And I should see "₹1,500"

  @TC-155 @REQ-20
  Scenario: TC-155: Guest user attempts to enroll and is prompted to log in
    Given I am a guest
    When I open the program "Full Stack Web Development Bootcamp"
    And I click "Enroll"
    Then the URL path should be "/auth"

  @TC-157 @REQ-24
  Scenario: TC-157: Save a program to the wishlist
    Given I am signed in as a new learner
    When I open the program "Full Stack Web Development Bootcamp"
    And I toggle Save on the program
    Then I should see a toast "Saved to wishlist"
    And the Save button should read "Saved"

  @TC-158 @REQ-24
  Scenario: TC-158: Remove a program from the wishlist
    Given I am signed in as a new learner
    And the learner has saved "Full Stack Web Development Bootcamp" to the wishlist
    When I open the program "Full Stack Web Development Bootcamp"
    Then the Save button should read "Saved"
    When I toggle Save on the program
    Then the Save button should read "Save"

  @TC-161 @REQ-24
  Scenario: TC-161: Attempt to save a program as a guest
    Given I am a guest
    When I open the program "Full Stack Web Development Bootcamp"
    And I toggle Save on the program
    Then the URL path should be "/auth"

  @TC-164 @REQ-25
  Scenario: TC-164: Display empty wishlist message when no programs are saved
    Given I am signed in as a new learner
    When I open "/dashboard"
    And I click "Wishlist"
    Then I should see "Nothing saved yet."

  @TC-162 @REQ-25
  Scenario: TC-162: Display one saved program with correct count, combined fee, and action buttons
    Given I am signed in as a new learner
    When I open the program "Full Stack Web Development Bootcamp"
    And I toggle Save on the program
    And I open "/dashboard"
    And I click "Wishlist"
    Then I should see "Saved programs"
    And I should see "₹1,500"
    And I should see "Full Stack Web Development Bootcamp"
    And I should see "Enroll"
    And I should see "Remove"
