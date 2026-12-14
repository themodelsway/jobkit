# interview/readiness Specification

## Purpose
Report evidence of readiness per area from the user's logged drills, read-only. Implemented in `readiness`.

## Requirements

### Requirement: Evidence labels, no single score
Each role-knowledge card and leadership question SHALL read as one of: Not tried, Some gaps, Solid, Self-rated (marked solid with no logged answer) or Due for review. The system SHALL NOT compute a single percentage.

#### Scenario: Two good days
- **WHEN** a card is graded 2 on two different days
- **THEN** its result is Solid

#### Scenario: Marked by hand
- **WHEN** a card is set to solid with no logged answer
- **THEN** its result is Self-rated

### Requirement: Only real answers count
Only log entries with a non-empty answer SHALL count, and tutor-lesson entries SHALL count only when the quiz was passed.

#### Scenario: Empty answer
- **WHEN** a log entry has no answer
- **THEN** it is ignored

### Requirement: Aging
A solid answer last drilled more than `--days` ago SHALL read Due for review; when `--days` is not given the window SHALL be the stored retest window (30 when none is stored). An item whose solid answers are all older than the window SHALL also be Due for review, whatever later lessons logged.

#### Scenario: Old solid answer
- **WHEN** the last solid answer is 45 days old
- **THEN** the result is Due for review

#### Scenario: Stored window
- **WHEN** the stored retest window is 60 and the last solid answer is 45 days old
- **THEN** the item is not due, and `--days 30` makes it due for that run

### Requirement: Story and leadership status
Stories SHALL be labeled empty, draft, done, done-rehearsed (done, with an answer logged within `--days`) or done-aging (done, but every logged answer is older). The label says attempted, not graded. Leadership questions SHALL show how many examples with content are filled against the target (up to three employers).

#### Scenario: Rehearsed story
- **WHEN** a done story is logged in a session
- **THEN** it is labeled done-rehearsed

#### Scenario: Old rehearsal
- **WHEN** the only logged answer for a done story is 45 days old
- **THEN** it is labeled done-aging

### Requirement: Limit to a job description
With `--jd` the report SHALL cover only role-knowledge cards and stories that the job description touches. A story touches the job description when its theme or one of its other themes is among the job description's themes.

#### Scenario: JD filter
- **WHEN** `--jd jd.txt` is given
- **THEN** unrelated cards are omitted

### Requirement: Read-only
The report SHALL NOT change any stored data.

#### Scenario: Run twice
- **WHEN** the report is run
- **THEN** the database is unchanged, including its modification time

### Requirement: List answers due for a retest
`readiness --due` SHALL list, instead of the report, the items that are Due for review or done-aging, each with its id, name, the date of its last good answer and its age in days. It SHALL be read-only, use the same window rules as the report, and print "none due" when the list is empty.

#### Scenario: Two items due
- **WHEN** two items have good answers older than the window and one has a recent one
- **THEN** only the two older items are listed with their ages

#### Scenario: Nothing due
- **WHEN** no item is due
- **THEN** the output says none are due and the exit status is 0

### Requirement: Limit to a target company
With `--target COMPANY` the report SHALL show evidence per company value: the value's state as defined for target companies, and the stories and leadership questions that match it, each with its existing label and how it matched. The system SHALL NOT compute a single percentage or rank companies.

#### Scenario: Value with a solid story
- **WHEN** a story that matches a value by theme is done-rehearsed
- **THEN** the value reads covered and lists that story with the label done-rehearsed

#### Scenario: Value matched only by word
- **WHEN** the only matches for a value are by word
- **THEN** the value reads possible and each item is marked matched by word

#### Scenario: Value with nothing
- **WHEN** a value has themes or hint words and no story or question matches
- **THEN** the value reads no story

#### Scenario: Value that cannot be matched
- **WHEN** a value lists no themes and no hint words
- **THEN** the value reads needs your judgment, never untested and never covered

#### Scenario: No score
- **WHEN** the company report is shown
- **THEN** it contains no overall percentage

#### Scenario: Company is always named
- **WHEN** `readiness` is run without `--target` while the profile has a default company
- **THEN** the report is the same as before this change

### Requirement: Company with a job description
`--target` MAY be combined with `--jd`, and the report SHALL then cover only what both select. Both SHALL narrow the same report, not produce two.

#### Scenario: Both filters
- **WHEN** `--target COMPANY --jd jd.txt` is given
- **THEN** every company value is still listed with its state, and under each only the items the job description also selects

### Requirement: Company report is read-only
The company report SHALL NOT change any stored data, and `--due` SHALL accept `--target` to list only due items that match a company value by theme or by word.

#### Scenario: Due for a company
- **WHEN** `--due --target COMPANY` is run and three items are due, one matching
- **THEN** only the matching item is listed

#### Scenario: Due, nothing matching
- **WHEN** `--due --target COMPANY` is run and no due item matches
- **THEN** the command says how many items are due in all and that none match this company

### Requirement: Role-question evidence

Readiness SHALL report evidence for stored role questions. `--role` SHALL select the questions for the named role, and with `--due` SHALL limit the results to its questions that are due for review.

#### Scenario: Role questions without cards

- **WHEN** the user has practiced a saved role question and has no knowledge-card catalog
- **THEN** readiness reports the question's result without requiring a catalog

### Requirement: Sessions in progress
The report SHALL start with the open sessions, most recently used first, each with its title, the number of items answered, the number of items in it and the date it was last practiced.

#### Scenario: One open session
- **WHEN** a session with 8 items has one logged item and is not closed
- **THEN** the report lists it as 1 of 8

#### Scenario: Nothing open
- **WHEN** no session is open
- **THEN** the section says there are none

### Requirement: Topic table
Role-knowledge cards, leadership questions and role questions SHALL be shown as rows of Topic, Latest result, Sessions practiced and Last practiced, weakest result first.

#### Scenario: With a job description
- **WHEN** `--jd` is given
- **THEN** every card it touches has a row, including those not tried

#### Scenario: Without a job description
- **WHEN** `--jd` is not given
- **THEN** only practiced items have rows and the rest are counted by area as not tried

### Requirement: Sessions practiced
The count SHALL be the number of different sessions holding an answer for the item that counts as real practice.

#### Scenario: Two sessions on one day
- **WHEN** a card is answered in two sessions on the same day
- **THEN** its row shows 2 sessions practiced and its result is judged by the same days as before

### Requirement: Dates in the report
Dates in the report's tables SHALL show the month, day and year, as in Dec 13, 2026.

#### Scenario: Practice in an earlier year
- **WHEN** an item was last practiced on 13 December 2025
- **THEN** its row reads Dec 13, 2025
