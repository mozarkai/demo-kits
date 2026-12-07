@module-GEN
Feature: Global shell, navigation, theme and 404

  @TC-181 @REQ-67
  Scenario: TC-181: Navigate to Programs page via footer link
    Given I am a guest
    When I open "/"
    And I scroll to the footer
    And I click the footer link "Finance"
    Then I should see "25 on the board"

  @TC-184 @REQ-67
  Scenario: TC-184: Verify footer content display
    Given I am a guest
    When I open "/"
    And I scroll to the footer
    Then I should see "Mentors"
    And I should see "Live events"
    And I should see "Help & support"
    And I should see "@edulearning.in"
    And I should see "Subscribe"

  @TC-93 @REQ-1
  Scenario: TC-93: Guest user sees Log in and Start learning on Landing Page
    Given I am a guest
    When I open "/"
    Then I should see "Log in"
    And I should see "Start learning"

  @TC-94 @REQ-1
  Scenario: TC-94: Signed-in learner sees My desk on Landing Page
    Given a registered learner exists
    When I log in as the learner
    And I open "/"
    And I click "My desk"
    Then the URL path should be "/dashboard"

  @TC-95 @REQ-1
  Scenario: TC-95: Signed-in learner does not see guest navigation options
    Given a registered learner exists
    When I log in as the learner
    And I open "/courses"
    Then I should not see "Start learning →"
    And I should see "My desk"

  @TC-98 @REQ-12
  Scenario: TC-98: Verify theme switches from dark to light on the current page
    Given the browser has no stored theme preference
    When I reload the page
    Then the theme should be "dark"
    When I switch to light theme
    Then the theme should be "light"

  @TC-100 @REQ-12
  Scenario: TC-100: Verify chosen light theme persists after page reload
    Given the browser has no stored theme preference
    When I reload the page
    And I switch to light theme
    And I reload the page
    Then the theme should be "light"

  @TC-102 @REQ-34
  Scenario: TC-102: Display of 404 page for a simple unknown route
    Given I am a guest
    When I open "/non-existent-page-123"
    Then I should see "Page not found"
    And I should see "/non-existent-page-123"
    And I should see "Back to home"
    And I should see "Browse programs"

  @TC-105 @REQ-34
  Scenario: TC-105: Path echoing with special characters on 404 page
    Given I am a guest
    When I open "/path/with/!@$*()_+-=;:'"
    Then I should see "Page not found"
    And I should see "/path/with/!@$*()_+-=;:'"

  @TC-103 @REQ-34
  Scenario: TC-103: Navigate to Home from 404 page
    Given I am a guest
    When I open "/invalid-path-xyz"
    And I click "Back to home"
    Then the URL path should be "/"

  @TC-104 @REQ-34
  Scenario: TC-104: Navigate to Programs from 404 page
    Given I am a guest
    When I open "/unknown-route-abc"
    And I click "Browse programs"
    Then the URL path should be "/courses"

  @TC-114 @REQ-78
  Scenario: TC-114: Home page content displays in single column at phone width
    Given the viewport is phone width
    And I am a guest
    When I open "/"
    Then the page should not scroll horizontally
    And I should see "Skills that"
