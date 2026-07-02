# RepoMind - Project Specification

Version: v0.3 (Current)
Status: Active Development

---

# Vision

RepoMind is an AI-first Repository Intelligence Engine.

Its goal is NOT to simply clone GitHub repositories or provide RAG.

RepoMind should understand a software repository the same way an experienced software engineer does.

Given any repository, RepoMind should be able to answer questions like:

- How does authentication work?
- Which files are responsible for payments?
- Which function calls this method?
- Where is JWT created?
- Which modules depend on this class?
- What breaks if I modify this file?
- Explain the architecture.
- Generate documentation.
- Find dead code.
- Suggest refactoring.

Ultimately RepoMind should become a "software engineer that understands codebases."

---

# High Level Architecture

Repository
        │
        ▼
Repository Acquisition
        │
        ▼
Language Detection
        │
        ▼
Language Parser
        │
        ▼
Entity Extraction
        │
        ▼
Indexes
        │
        ▼
Resolvers
        │
        ▼
Knowledge Graph
        │
        ▼
Statistics + Search
        │
        ▼
Embeddings
        │
        ▼
GraphRAG
        │
        ▼
AI Engine

---

# Current Backend Architecture

app/

builders/
    entity_builder.py

entities/
    base_entity.py
    function_entity.py
    class_entity.py
    import_entity.py
    call_entity.py
    relationship_entity.py

graph/
    graph.py
    graph_builder.py
    builders/
        edge_builder.py
        node_builder.py

parsers/
    base/
    parser_factory.py
    python/
        parser.py
        extractor.py
        resolver.py
        queries/

query_engine/

routers/
    github.py

services/
    analysis_service.py
    repository_analyzer.py
    github_service.py
    code_service.py
    file_service.py
    language_service.py

index/
    symbol_index.py
    call_index.py
    dependency_index.py

tests/

---

# Current Parsing Pipeline

Repository

↓

Language Parser

↓

Extract Entities

↓

Repository Analyzer

↓

Indexes

↓

Graph Builder

↓

Knowledge Graph

Currently there is no dedicated Resolver layer.
That needs to be added.

---

# Current Graph

Implemented Relations

✓ CONTAINS

✓ DECLARES

✓ IMPORTS

✓ CALLS

✓ RESOLVES_TO

Missing Relations

DEPENDS_ON

INHERITS

IMPLEMENTS

USES

REFERENCES

RETURNS

THROWS

DECORATED_BY

HAS_ATTRIBUTE

OWNS

---

# Completed Features

Repository

✓ Clone Git Repository

✓ Repository Tree

✓ Read File

Parser (Python)

✓ Functions

✓ Classes

✓ Imports

✓ Calls

Entities

✓ FunctionEntity

✓ ClassEntity

✓ ImportEntity

✓ CallEntity

Knowledge Graph

✓ Graph Nodes

✓ Graph Edges

✓ CONTAINS

✓ DECLARES

✓ IMPORTS

✓ CALLS

✓ RESOLVES_TO

Indexes

✓ Symbol Index

✓ Call Index

✓ Dependency Index (basic)

Backend APIs

✓ /clone

✓ /tree

✓ /file

✓ /analyze

Current Tests

✓ Parser Tests

✓ Graph Tests

✓ Analysis Tests

✓ Symbol Index Tests

✓ Call Index Tests

---

# Remaining Python Parser Features

Variables

Global Variables

Constants

Assignments

Decorators

Inheritance

Class Attributes

Instance Attributes

Abstract Classes

Enums

Exceptions

Async Functions

Generators

Context Managers

Type Aliases

Lambdas

Docstrings

Comments

---

# Resolver Layer (Highest Priority)

Currently RepoMind extracts entities but does not resolve relationships correctly.

Need to implement:

## Symbol Resolver

Resolve

login()

↓

auth.py/login()

instead of only

callee = "login"

---

## Import Resolver

Resolve

from flask import Flask

↓

Flask Class Entity

---

## Dependency Resolver

Differentiate between

Internal imports

External libraries

Standard Library

---

## Type Resolver

Resolve

User

↓

models/user.py

---

# Indexes Needed

Current

✓ Symbol Index

✓ Dependency Index

✓ Call Index

Need

File Index

Package Index

Module Index

Class Index

Function Index

Variable Index

---

# Repository Statistics

Need to calculate

Files

Functions

Classes

Imports

Calls

LOC

Cyclomatic Complexity

Fan-In

Fan-Out

Maintainability

Dead Code

Duplicate Code

Code Smells

---

# Search Engine

Natural Language Search

Function Search

Class Search

Variable Search

Import Search

Documentation Search

Semantic Search

---

# Knowledge Graph Goals

Repository

↓

Package

↓

File

↓

Class

↓

Method

↓

Variables

↓

Calls

↓

Dependencies

↓

Embeddings

Everything should become a graph node.

---

# Multi-language Support

Python (Current)

Need

Java

JavaScript

TypeScript

Go

Rust

C++

C#

PHP

Ruby

Kotlin

Swift

Each language must implement the same parser interface.

---

# Backend APIs (Final)

POST /clone

GET /tree

GET /file

GET /analyze

GET /graph

GET /statistics

GET /symbols

GET /dependencies

GET /search

POST /chat

GET /context

GET /documentation

POST /refactor

---

# AI Pipeline

Repository

↓

Knowledge Graph

↓

Embeddings

↓

GraphRAG

↓

LLM Context Builder

↓

AI Chat

---

# AI Features

Explain Repository

Architecture Explanation

Authentication Flow

Dependency Analysis

Dead Code Detection

Documentation Generation

Code Summaries

Refactoring Suggestions

Security Analysis

Impact Analysis

---

# Documentation Engine

Generate

README

API Documentation

Architecture Docs

Sequence Diagrams

Class Diagrams

Dependency Diagrams

UML

---

# Performance Improvements

Repository Cache

Graph Cache

Incremental Parsing

Background Workers

Parallel Parsing

Neo4j Export

---

# Frontend (Handled Separately)

Repository Explorer

Repository Tree

Code Viewer

Knowledge Graph

Dependency Graph

Call Graph

Metrics Dashboard

Search

AI Chat

Documentation

Frontend should ONLY consume backend APIs.

---

# Development Principles

1. Backend first.

2. Complete one subsystem before starting another.

3. Prefer complete file replacements over small edits.

4. Every language should plug into the same parser interface.

5. Keep parsers language-specific but keep graph generic.

6. Keep AI completely independent of parser implementations.

7. Knowledge Graph is the source of truth.

8. Everything eventually becomes a graph node.

9. Avoid duplicated logic.

10. Build RepoMind like a production product, not a college project.

---

# Current Progress Estimate

Repository Acquisition      ██████████ 90%

Python Parser              ██████░░░░ 60%

Knowledge Graph            ████░░░░░░ 40%

Indexes                    ██░░░░░░░░ 20%

Resolvers                  ░░░░░░░░░░ 0%

Repository Metrics         ░░░░░░░░░░ 0%

Search                     ░░░░░░░░░░ 0%

Embeddings                 ░░░░░░░░░░ 0%

GraphRAG                   ░░░░░░░░░░ 0%

AI Engine                  ░░░░░░░░░░ 0%

Overall Progress ≈ 20–25%

---

# Immediate Next Milestone

Highest Priority

1. Complete Resolver Layer

2. Complete Python Parser

3. Complete Repository Statistics

4. Improve Knowledge Graph

5. Complete Backend APIs

Only after Python is feature-complete should additional languages be implemented.

The backend should reach a stable "Python Complete" milestone before GraphRAG, AI Chat, or enterprise features are added.