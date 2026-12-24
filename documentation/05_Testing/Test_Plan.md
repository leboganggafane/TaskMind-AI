# Test Plan — TaskMind AI

**Version:** 1.2  
**Date:** 24 December 2026  
**Project:** TaskMind AI

## 1. Introduction

This document defines the testing approach for TaskMind AI. Testing verifies that the application's functional requirements, data persistence, intelligence processing and user interactions operate as expected.

## 2. Testing Objectives

- Verify note creation, editing, retrieval and deletion.
- Verify task creation and lifecycle management.
- Confirm that notes and tasks persist in SQLite.
- Verify task extraction, ownership, deadlines and priorities.
- Test assistant questions and conversational context.
- Verify local processing and Gemini fallback behaviour.
- Identify defects before project submission.

## 3. Testing Scope

Testing covers:

- Smart Notes.
- Task Management.
- Dashboard and analytics.
- Assistant and conversation management.
- Database operations.
- Native intelligence engine.
- Optional Gemini integration.
- Input validation and error handling.

## 4. Testing Types

| Testing type | Purpose |
|---|---|
| Unit testing | Verify individual functions and components |
| Integration testing | Verify interaction between application modules |
| Database testing | Verify persistence and relationships |
| Functional testing | Verify application features |
| Validation testing | Verify handling of invalid input |
| Manual testing | Verify the application through its interface |
| Fallback testing | Verify operation when Gemini is unavailable |

## 5. Functional Test Cases

| ID | Test scenario | Expected result |
|---|---|---|
| TC-01 | Save a non-empty note | Note is saved successfully |
| TC-02 | Submit an empty note | Validation prevents saving |
| TC-03 | Edit an existing note | Updated content is persisted |
| TC-04 | Delete a note | Note is removed and related tasks are preserved |
| TC-05 | Generate note summary | Summary is displayed |
| TC-06 | Extract tasks from a note | Actionable suggestions are displayed |
| TC-07 | Approve task suggestions | Approved tasks are saved |
| TC-08 | Create a manual task | Task appears in the task list |
| TC-09 | Edit a task | Updated task details are saved |
| TC-10 | Complete a task | Task status changes to Completed |
| TC-11 | Delete a task | Task is removed |
| TC-12 | Filter by priority | Matching tasks are displayed |
| TC-13 | Filter by status | Matching tasks are displayed |
| TC-14 | View dashboard | Task statistics and analytics are displayed |
| TC-15 | Ask assistant about tasks | Relevant task information is returned |
| TC-16 | Ask a follow-up question | Previous conversation filters are retained |
| TC-17 | Start a new conversation | Previous conversation context is cleared |
| TC-18 | Gemini is unavailable | Supported local processing remains available |

## 6. Intelligence Test Cases

The native intelligence engine is tested for:

- Task description extraction.
- Individual owner recognition.
- Team task recognition.
- Explicit deadline extraction.
- Priority detection.
- Contextual priority interpretation.
- Handling empty and invalid input.
- Recognition of standalone action statements.
- Separation of individual list items.
- Exclusion of completed activities from suggested tasks.

## 7. Sample Note Testing

Three sample note sets are provided in the `samples/` directory.

| Sample | Main test objective | Manual result |
|---|---|---|
| 01_meeting_notes.txt | Meeting actions, assigned owners and relative dates | Tested |
| 02_personal_notes.txt | Personal reminders and deadline extraction | Tested |
| 03_project_notes.txt | Project responsibilities and priority interpretation | Tested |

Manual testing confirmed that the application could generate summaries, extract actionable tasks, identify specified owners and recognise explicit deadlines.

The sample tests also highlighted areas requiring further refinement, particularly priority interpretation and the association of contextual priority statements with individual tasks.

## 8. Automated Testing

The project uses pytest.

Run the full test suite using:

```cmd
python -m pytest -v
```

### Recorded Test Results

**Execution date:** 24 December 2026

| Result | Count |
|---|---:|
| Tests collected | 84 |
| Passed | 84 |
| Failed | 0 |

All 84 automated tests passed during the latest recorded full test execution.

The suite includes tests for text processing, summarisation, task extraction, priority handling, assistant behaviour and supporting application components.

## 9. Error and Fallback Testing

During cloud provider testing, Gemini returned an HTTP 429 response due to quota limitations.

The application used its native intelligence engine as a fallback.

Expected behaviour:

- The application remains usable.
- Local processing continues where supported.
- Existing notes and tasks remain stored locally.
- Cloud provider failure does not automatically delete user data.

## 10. Test Environment

| Component | Environment |
|---|---|
| Operating system | Windows |
| Programming language | Python 3.14.6 |
| Interface framework | Streamlit 1.69.0 |
| Database | SQLite |
| Test framework | pytest 9.2.0 |
| Cloud AI | Google Gemini (optional) |

## 11. Acceptance Criteria

The application is considered ready for submission when:

- Core note and task operations work correctly.
- Database persistence is reliable.
- Extracted task suggestions can be reviewed before saving.
- The assistant can answer supported questions.
- The local intelligence engine works without Gemini.
- The automated test suite passes.
- The three sample note sets have been manually evaluated.
- Documentation and installation instructions are complete.
- Repository security and deployment preparation are completed.

## 12. Conclusion

TaskMind AI has an automated test suite covering its database, intelligence engine, assistant, conversation handling, text processing and supporting modules.

The latest recorded test execution achieved 84 passing tests with no failures.

Manual testing of all three sample note sets was also completed. The testing process confirmed the application's core note-analysis and task-management workflow while identifying opportunities for further improvement in contextual priority interpretation.

These results provide a foundation for final project review and submission preparation.