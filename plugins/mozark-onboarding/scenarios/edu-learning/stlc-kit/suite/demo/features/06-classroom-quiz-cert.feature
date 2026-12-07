@module-LMS
Feature: Classroom, quiz and certificates

  @TC-16 @REQ-38
  Scenario: TC-16: Non-enrolled learner views restricted classroom page
    Given I am a guest
    When I open the classroom for "Full Stack Web Development Bootcamp"
    Then I should see "This room is reserved."
    And I should see "₹1,500"
    And I should see "View course details"

  @TC-167 @REQ-40
  Scenario: TC-167: Enrolled learner plays a lesson video without restrictions
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I pay for the program
    And I open the classroom for "Full Stack Web Development Bootcamp"
    And I play the lesson video
    Then the lesson video should be playable

  @TC-46 @REQ-41
  Scenario: TC-46: Verify lesson completion persistence after page reload
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    And the learner has completed 1 of the lessons in "Full Stack Web Development Bootcamp"
    When I open the classroom for "Full Stack Web Development Bootcamp"
    Then lesson "01.01" should be marked done
    When I reload the page
    Then lesson "01.01" should be marked done

  @TC-151 @REQ-19
  Scenario: TC-151: Expand Module 02 to view its lessons and durations
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open the classroom for "Full Stack Web Development Bootcamp"
    And I expand module "M02"
    Then module "M02" should list 4 lessons with durations

  @TC-17 @REQ-46
  Scenario: TC-17: Non-enrolled learner sees locked quiz and view program option
    Given I am signed in as a new learner
    When I open the quiz for "Full Stack Web Development Bootcamp"
    Then I should see "This quiz is locked"
    And I should see "View program"

  @TC-18 @REQ-46
  Scenario: TC-18: Enrolled learner successfully accesses quiz
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open the classroom for "Full Stack Web Development Bootcamp"
    And I click "Take the quiz"
    Then I should see "Q 1 of 5"
    And I should not see "This quiz is locked"

  @TC-19 @REQ-47
  Scenario: TC-19: Initial quiz introduction displays correct details before first attempt
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open the classroom for "Full Stack Web Development Bootcamp"
    And I click "Take the quiz"
    Then I should see "Questions"
    And I should see "60%"
    And I should see "Attempts"
    And I should see "Best score"

  @TC-26 @REQ-51
  Scenario: TC-26: Quiz results display per-question correctness, correct answer, and explanation
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open the quiz for "Full Stack Web Development Bootcamp"
    And I answer the quiz with 4 of 5 correct and submit
    Then I should see "Correct"
    And I should see "Incorrect"
    And every question in the results should show an explanation

  @TC-28 @REQ-53
  Scenario: TC-28: Display of 0% progress program under "Almost there"
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open "/certificates"
    Then the "In progress" tile should show "01"
    And I should see "Full Stack Web Development Bootcamp"
    And I should see "0%"
    And I should see "Continue"

  @TC-91 @REQ-54
  Scenario: TC-91: Certificate issued after completing all lessons with correct ID format and issue date
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open the classroom for "Full Stack Web Development Bootcamp"
    And I select every lesson in the course outline
    Then the course outline should show "100% done"
    When I open "/certificates"
    And I click "View certificate"
    Then I should see "Full Stack Web Development Bootcamp"
    And I should see "EDU-"
    And I should see "Issued"

  @TC-92 @REQ-54
  Scenario: TC-92: No certificate issued when not all lessons are completed
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    And the learner has completed 11 of the lessons in "Full Stack Web Development Bootcamp"
    When I open "/certificates"
    Then the "Earned" tile should show "00"
    And I should see "Full Stack Web Development Bootcamp"

  @TC-32 @REQ-57
  Scenario: TC-32: Non-enrolled learner cannot view certificate
    Given I am signed in as a new learner
    When I open "/certificates/EDU-3GA7-G5JZ"
    Then I should see "Certificate unavailable"
