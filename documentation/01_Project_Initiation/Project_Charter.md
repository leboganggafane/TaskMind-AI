# Project Charter — TaskMind AI

**Version:** 1.0 | **Status:** Approved baseline | **Date:** 22 December 2026

## Purpose
Develop a personal AI productivity application that converts unstructured notes into summaries and reviewable action items.

## Problem
Responsibilities and deadlines can be buried in unstructured notes, making them difficult to track.

## Objectives
- Capture and manage notes.
- Generate concise AI summaries.
- Extract action items with owners and dates only when explicitly supported by the note.
- Let the user review, edit and approve suggestions before saving.
- Manage priorities, due dates and completion status.
- Persist information in local SQLite.
- Provide a contextual AI assistant.
- Publish source code, tests and documentation.

## Scope
Single-user application; Python, Streamlit, SQLite and Gemini API.

## Out of scope for v1
Multi-user collaboration, native mobile apps, subscriptions, enterprise authentication and external calendar integration.

## Success measures
The user can save notes, analyse them, review suggested tasks, manage tasks, and retain data after restart. Three test note sets are included.
