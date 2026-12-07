@module-CAT
Feature: Programs catalogue and search

  Background:
    Given I am a guest

  @TC-132 @REQ-9
  Scenario: TC-132: Verify initial program catalogue display count and header
    When I open "/"
    And I click "Browse programs"
    Then I should see "25 on the board"
    And 25 programs should be listed

  @TC-136 @REQ-10
  Scenario: TC-136: Filter programs by Finance category
    When I open "/courses"
    And I select the category "Finance"
    Then 5 programs should be listed
    And every listed program should be in the "Finance" field

  @TC-137 @REQ-10
  Scenario: TC-137: Filter programs by Technology category
    When I open "/courses"
    And I select the category "Technology"
    Then 6 programs should be listed
    And every listed program should be in the "Technology" field

  @TC-138 @REQ-10
  Scenario: TC-138: Display correct program counts on all category tabs
    When I open "/courses"
    Then the category tab "All" should show "25"
    And the category tab "Finance" should show "05"
    And the category tab "Technology" should show "06"
    And the category tab "Analytics" should show "05"
    And the category tab "Marketing" should show "05"
    And the category tab "Management" should show "04"

  @TC-139 @REQ-11
  Scenario: TC-139: Search for existing programs using a keyword
    When I open "/courses"
    And I search programs for "python"
    Then the result summary should read "02 results for “python”"
    And 2 programs should be listed

  @TC-141 @REQ-11
  Scenario: TC-141: Clear applied search filters
    When I open "/courses"
    And I search programs for "python"
    And I clear the search filters
    Then I should see "25 on the board"
    And 25 programs should be listed

  @TC-143 @REQ-13
  Scenario: TC-143: Verify programs are sorted by price from low to high
    When I open "/courses"
    And I sort programs by "Price: low to high"
    Then program fees should be in ascending order

  @TC-144 @REQ-13
  Scenario: TC-144: Verify programs are sorted by price from high to low
    When I open "/courses"
    And I sort programs by "Price: high to low"
    Then program fees should be in descending order

  @TC-147 @REQ-14
  Scenario: TC-147: Restore all programs by clicking 'Show everything' from empty state
    When I open "/courses"
    And I search programs for "zzzzqqq"
    Then the result summary should read "00 results"
    And I should see "Nothing matches."
    When I click "Show everything"
    Then I should see "25 on the board"
    And 25 programs should be listed
