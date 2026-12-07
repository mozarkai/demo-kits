@module-CHK
Feature: Checkout, coupons, study plan and learner home

  @TC-166 @REQ-26
  Scenario: TC-166: Checkout page displays pre-filled user details, program summary, and inclusions for a logged-in learner
    Given I am signed in as a new learner
    When I open the program "Full Stack Web Development Bootcamp"
    And I click "Enroll"
    Then I should see the signed-in email of the learner
    And the "Full name" field should be prefilled with the learner name
    And the "Email" field should be prefilled with the learner email
    And I should see "You're enrolling in"
    And I should see "Master modern web development with React"
    And I should see "03 modules, 12 video lessons"
    And I should see "Mentor feedback on every assignment"

  @TC-169 @REQ-27
  Scenario: TC-169: Verify suggested study pace details
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    Then I should see "182 days"
    And I should see "1 hr / day"
    And I should see "Relaxed pace"

  @TC-170 @REQ-27
  Scenario: TC-170: Verify 1 week study pace details
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I choose the study pace "1 week"
    Then I should see "7 days"
    And I should see "26 hrs"

  @TC-177 @REQ-28
  Scenario: TC-177: Apply a valid coupon code (EDU20) and verify total update
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I apply the coupon code "EDU20"
    Then I should see "−₹300"
    And the total due should be "₹1,200"

  @TC-4 @REQ-29
  Scenario: TC-4: Pay button displays correct amount with EDU20 coupon
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I tap the offer "EDU20"
    Then the Pay button should read "Pay ₹1,200"

  @TC-3 @REQ-28
  Scenario: TC-3: Apply an invalid coupon code (BADCODE) and verify error message
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I apply the coupon code "BADCODE"
    Then I should see an error toast containing "isn't a valid coupon code"
    And the total due should be "₹1,500"

  @TC-10 @REQ-32
  Scenario: TC-10: Verify dashboard displays zero statistics and 'Your first program starts here.' for new learners
    Given a registered learner exists
    When I log in as the learner
    Then the "Enrolled" tile should show "0"
    And the "Lessons done" tile should show "0"
    And the "Completion" tile should show "0%"
    And the "Video content" tile should show "0h"
    And I should see "Your first program starts here."

  @TC-11 @REQ-32
  Scenario: TC-11: Verify dashboard displays correct enrolment and video content for one enrolled program
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open "/dashboard"
    Then the "Enrolled" tile should show "1"
    And the "Video content" tile should show "4.6h"
