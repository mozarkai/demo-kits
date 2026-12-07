@module-ORD
Feature: Orders, invoices and mentors

  @TC-36 @REQ-58
  Scenario: TC-36: Display of one paid order with coupon and correct counts
    Given I am signed in as a new learner
    When I open checkout for "Full Stack Web Development Bootcamp"
    And I tap the offer "EDU20"
    And I pay for the program
    And I click "Orders"
    Then I should see "Paid1"
    And I should see "EDU20"
    And I should see "₹1,200"

  @TC-38 @REQ-58
  Scenario: TC-38: "View invoice" option present for a paid order
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp"
    When I open "/dashboard"
    And I click "Orders"
    Then I should see "View invoice"

  @TC-42 @REQ-59
  Scenario: TC-42: Invoice displays correct amounts for EDU20 coupon and all required details
    Given I am signed in as a learner enrolled in "Full Stack Web Development Bootcamp" with coupon "EDU20"
    When I open "/orders"
    And I click "View invoice"
    Then I should see "Paid in full"
    And I should see "Rajesh Kumar"
    And I should see "Coupon discount (EDU20)"
    And I should see "−₹300"
    And I should see "₹1,200"

  @TC-45 @REQ-60
  Scenario: TC-45: Display 'not found' for non-existent order ID
    Given I am signed in as a new learner
    When I open "/orders/order_doesnotexist"
    Then I should see "We couldn't find that order."

  @TC-48 @REQ-61
  Scenario: TC-48: Filter mentors by Technology field
    Given I am a guest
    When I open "/"
    And I click "Mentors"
    And I filter mentors by "Technology"
    Then the mentor list should include "Vikram Mehta"
    And I should not see "Rohan Desai"

  @TC-54 @REQ-61
  Scenario: TC-54: Search for a mentor by name
    Given I am a guest
    When I open "/mentors"
    And I search mentors for "Rajesh Kumar"
    Then 1 mentor cards should be listed
    And the mentor list should include "Rajesh Kumar"

  @TC-55 @REQ-61
  Scenario: TC-55: Search for a non-existent mentor
    Given I am a guest
    When I open "/mentors"
    And I search mentors for "NonExistentMentor123"
    Then 0 mentor cards should be listed
    And I should see "No mentors found"

  @TC-53 @REQ-61
  Scenario: TC-53: Verify all required details are displayed on mentor cards
    Given I am a guest
    When I open "/mentors"
    Then every mentor card should show rating, experience, languages, price and next slot

  @TC-59 @REQ-63
  Scenario: TC-59: Verify mentor session availability is displayed for 14 days
    Given I am signed in as a new learner
    When I open "/mentors/meera-iyer"
    Then the booking calendar should show 14 days with open-slot counts

  @TC-64 @REQ-63
  Scenario: TC-64: Verify 'Taken' time slots cannot be chosen on Sat 21 Nov
    Given I am signed in as a new learner
    When I open "/mentors/meera-iyer"
    And I pick the first booking date with open slots
    Then taken time slots should not be selectable

  @TC-58 @REQ-63
  Scenario: TC-58: Attempt to book a session without selecting a topic
    Given I am signed in as a new learner
    When I open "/mentors/meera-iyer"
    And I pick the first booking date with open slots
    And I pick the first open time slot
    Then the "Review booking" button should be disabled

  @TC-63 @REQ-63
  Scenario: TC-63: Verify all displayed mentor session times are in IST
    Given I am signed in as a new learner
    When I open "/mentors/meera-iyer"
    Then I should see "Times in IST"
