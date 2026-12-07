@module-HERO
Feature: Key journeys, steps mirror the TCM test cases one-to-one

  @TC-1 @REQ-15
  Scenario: TC-1: Search for program name with '+' special characters
    When In the 'Search input' field, enter "C++"
    Then Press Enter or click the search icon: relevant programs or 'Nothing matches.' show and no error toast appears

  @TC-112 @REQ-15
  Scenario: TC-112: Search with a single opening parenthesis
    When In the 'Search input' field, enter "("
    Then Press Enter or click the search icon: relevant programs or 'Nothing matches.' show and no error toast appears

  @TC-123 @REQ-15
  Scenario: TC-123: Search with a single asterisk
    When In the 'Search input' field, enter "*"
    Then Press Enter or click the search icon: relevant programs or 'Nothing matches.' show and no error toast appears

  @TC-178 @REQ-16
  Scenario: TC-178: Search for a program with both leading and trailing spaces
    Given Navigate to the Programs Page
    When In the 'Search input' field, enter " python " with both leading and trailing spaces
    Then Press Enter or click the search icon: the list shows "02 results for “python”" and the two python programs

  @TC-183 @REQ-67
  Scenario: TC-183: Navigate to Help Centre page via footer link
    Given Launch the Edu LEARNING application
    When Scroll to the bottom of the page to locate the footer
    Then Click the footer help link "Help & support": the Help Centre page is displayed

  @TC-35 @REQ-41
  Scenario: TC-35: Verify lesson completion toast and outline tick for the first lesson
    Given Navigate to the CLASSROOM as a learner enrolled in "Full Stack Web Development Bootcamp"
    When Select "Full Stack Web Development Bootcamp": the course outline shows "0% done"
    And Select and play the first lesson "01.01" to 100% completion: a "Lesson complete" toast appears
    Then Observe the course outline: "01.01" is marked with a tick

  @TC-68 @REQ-41
  Scenario: TC-68: Attempt to complete a lesson without watching the full video
    Given Navigate to the CLASSROOM as a learner enrolled in "Full Stack Web Development Bootcamp"
    When Select and play "01.01" for a partial duration of 5 seconds
    And Navigate away from the lesson to the Dashboard
    Then Navigate back to the CLASSROOM: "01.01" is NOT ticked and progress remains "0% done"

  @TC-66 @REQ-70
  Scenario: TC-66: Verify Help Centre search input and icon are present
    Given Navigate to the Help Centre by clicking "QUESTIONS" in the main navigation: the "Help centre" title is displayed
    When the search input field with placeholder "Search refunds, certificates, coupons" is visible
    Then a search icon is visible next to the search input
